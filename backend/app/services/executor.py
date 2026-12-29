import base64
import time

import httpx
from fastapi import HTTPException

from ..config import settings
from ..languages import RUNTIMES, Language
from ..repositories.questions import Question, TestCase


def encode(text: str) -> str:
    return base64.b64encode(text.encode()).decode()


def decode(text: str | None) -> str:
    return base64.b64decode(text).decode(errors="replace")[:10000] if text else ""


def call(method: str, path: str, **kwargs) -> dict:
    if not settings.judge0_url:
        raise HTTPException(503, "Code execution is not set up yet.")
    headers = {}
    if settings.judge0_auth_header:
        headers[settings.judge0_auth_header] = settings.judge0_auth_value
    if settings.judge0_host:
        headers["X-RapidAPI-Host"] = settings.judge0_host
    try:
        res = httpx.request(method, settings.judge0_url.rstrip("/") + path,
                            headers=headers, timeout=30, **kwargs)
    except httpx.HTTPError:
        raise HTTPException(503, "Can't reach the code runner.")
    if res.status_code == 429:
        raise HTTPException(429, "Code runner limit reached. Try again later.")
    if res.is_error:
        raise HTTPException(503, f"Code runner refused the request ({res.status_code}).")
    return res.json()


NAMES = {Language.python: ("python", "main.py"), Language.java: ("java", "Main.java"),
         Language.cpp: ("c++", "main.cpp"), Language.rust: ("rust", "main.rs")}


def tidy(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def run_piston(code: str, language: Language, test: TestCase) -> dict:
    name, filename = NAMES[language]
    limit = 2000 * RUNTIMES[language]["time_multiplier"]
    body = {"language": name, "version": "*", "files": [{"name": filename, "content": code}],
            "stdin": test.input, "run_timeout": limit, "run_cpu_time": limit,
            "compile_timeout": 20000, "compile_cpu_time": 20000, "run_memory_limit": 268435456}
    try:
        res = httpx.post(settings.piston_url.rstrip("/") + "/api/v2/execute", json=body, timeout=60)
    except httpx.HTTPError:
        raise HTTPException(503, "Can't reach Piston. Check that Docker is running.")
    if res.is_error:
        raise HTTPException(503, f"Piston refused the request: {res.text[:200]}")
    data = res.json()
    compiled, ran = data.get("compile") or {}, data.get("run") or {}
    out, err, compile_output = ran.get("stdout") or "", ran.get("stderr") or "", ""
    if compiled.get("code", 0) != 0:
        status_id, status = 6, "Compilation Error"
        compile_output = (compiled.get("output") or "")[:10000]
    elif ran.get("signal") == "SIGKILL":
        status_id, status = 5, "Time or Memory Limit Exceeded"
    elif ran.get("code") != 0:
        status_id, status = 11, "Runtime Error"
    elif tidy(out) != tidy(test.output):
        status_id, status = 4, "Wrong Answer"
    else:
        status_id, status = 3, "Accepted"
    memory = ran.get("memory")
    seconds = ran.get("wall_time")
    return {"status_id": status_id, "status": status, "stdout": out[:10000], "stderr": err[:10000],
            "compile_output": compile_output,
            "time": None if seconds is None else str(seconds / 1000),
            "memory_kb": None if memory is None else memory // 1024}


def execute(code: str, language: Language, test: TestCase) -> dict:
    """Runs one test case on Judge0. Code never runs on this server."""
    if settings.mock_executor:  # simulation, for testing only
        ok = "MOCK_PASS" in code
        return {"status_id": 3 if ok else 4, "status": "Simulated", "stdout": "",
                "stderr": "", "compile_output": "", "time": None, "memory_kb": None}
    if settings.piston_url:
        return run_piston(code, language, test)
    runtime = RUNTIMES[language]
    body = {"language_id": runtime["judge0_id"], "source_code": encode(code),
            "stdin": encode(test.input), "expected_output": encode(test.output),
            "cpu_time_limit": 2 * runtime["time_multiplier"],
            "memory_limit": 256000, "enable_network": False}
    data = call("POST", "/submissions?base64_encoded=true&wait=true", json=body)
    for _ in range(20):  # some servers return only a token, so poll for the result
        if data.get("status", {}).get("id", 0) >= 3:
            break
        time.sleep(1)
        data = call("GET", f"/submissions/{data['token']}?base64_encoded=true")
    status = data.get("status", {})
    if status.get("id", 0) not in range(3, 13):  # unfinished or a runner fault
        raise HTTPException(503, "The code runner could not finish. Try again.")
    return {"status_id": status["id"], "status": status["description"],
            "stdout": decode(data.get("stdout")), "stderr": decode(data.get("stderr")),
            "compile_output": decode(data.get("compile_output")),
            "time": data.get("time"), "memory_kb": data.get("memory")}


def run_samples(code: str, language: Language, question: Question) -> list[dict]:
    results = []
    for test in question.sample_tests:
        result = execute(code, language, test)
        results.append({**result, "input": test.input, "expected": test.output,
                        "passed": result["status_id"] == 3})
    return results


def run_hidden_tests(code: str, language: Language, question: Question) -> dict:
    """Stops at the first failure. Never returns inputs, stdout or stderr."""
    total, passed, status, compile_output = len(question.hidden_tests), 0, "Accepted", ""
    for test in question.hidden_tests:
        result = execute(code, language, test)
        if result["status_id"] != 3:
            if status == "Accepted":
                status = result["status"]  # report the first failure
            if result["status_id"] == 6:  # compiler messages hold no test data
                compile_output = result["compile_output"]
                break  # it can't compile, so the other tests would fail too
            continue
        passed += 1
    return {"tests_passed": passed, "tests_total": total, "status": status,
            "compile_output": compile_output, "solved": passed == total,
            "simulated": settings.mock_executor}

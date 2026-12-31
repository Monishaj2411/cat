import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from dotenv import dotenv_values

env = dotenv_values(".env")
url = env.get("TEST_DATABASE_URL")
if not url or url in (env.get("DATABASE_URL"), env.get("DIRECT_DATABASE_URL")):
    pytest.skip("Set TEST_DATABASE_URL to a separate Neon branch.", allow_module_level=True)
os.environ.update(DATABASE_URL=url, DIRECT_DATABASE_URL="", MOCK_EXECUTOR="true")

from fastapi.testclient import TestClient  # noqa: E402

from app.ai.providers import AIError, get_provider  # noqa: E402
from app.config import settings  # noqa: E402
from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.blueprint import BLUEPRINT  # noqa: E402
from app.seed import seed  # noqa: E402


def register(name):
    client = TestClient(app)
    body = {"username": name, "email": f"{name}@example.com", "password": "TestPass123"}
    assert client.post("/api/auth/register", json=body).status_code == 201
    assert client.post("/api/auth/register", json=body).status_code == 409
    return client


def test_assessment_flow():
    Base.metadata.create_all(engine)
    seed()
    me, other = register("t" + uuid4().hex[:8]), register("t" + uuid4().hex[:8])
    level2 = {"language": "Python", "level": 2}
    assert me.post("/api/assessments", json=level2).status_code == 403
    start = {"language": "Python", "level": 1}
    a = me.post("/api/assessments", json=start).json()
    assert me.post("/api/assessments", json=start).json()["question_ids"] == a["question_ids"]
    assert other.get(f"/api/assessments/{a['id']}").status_code == 404
    for qid in a["question_ids"]:
        assert "hidden_tests" not in me.get(f"/api/questions/{qid}?language=Python").json()
        work = {"attempt_id": a["id"], "question_id": qid, "code": "MOCK_PASS"}
        with ThreadPoolExecutor(4) as pool:  # simultaneous submissions
            replies = list(pool.map(lambda _: me.post("/api/submissions", json=work), range(4)))
        assert all(r.json()["solved"] for r in replies)
    assert me.post(f"/api/assessments/{a['id']}/finish").json()["percentage"] == 100
    assert me.post("/api/assessments", json=level2).status_code == 200
    assert me.post("/api/assessments", json={**level2, "language": "Java"}).status_code == 403
    assert me.get("/api/leaderboards/python").status_code == 200
    kinds = {x["type"] for x in me.get("/api/users/me/activity").json()}
    assert {"registration", "question_solved", "assessment_completed", "level_unlocked"} <= kinds


def test_auth_profile_and_ai():
    name = "u" + uuid4().hex[:8]
    me, anon = register(name), TestClient(app)
    assert anon.get("/api/dashboard?language=Python").status_code == 401
    bad = {"email": f"{name}@example.com", "password": "wrong-password"}
    assert anon.post("/api/auth/login", json=bad).status_code == 401
    assert anon.post("/api/auth/login", json={**bad, "password": "TestPass123"}).status_code == 200
    assert me.patch("/api/auth/me", json={"username": name + "x"}).json()["username"] == name + "x"
    assert me.patch("/api/auth/me", json={"username": "a b"}).status_code == 422
    assert me.get("/api/dashboard?language=Rust").json()["stats"]["questions_attempted"] == 0
    with pytest.raises(AIError):
        get_provider()
    assert me.post("/api/auth/logout").status_code == 204
    assert me.get("/api/auth/me").status_code == 401


def test_hint_timer_and_rate_limit(monkeypatch):
    name = "r" + uuid4().hex[:8]
    me = register(name)
    start = {"language": "Java", "level": 1}
    a = me.post("/api/assessments", json=start).json()
    work = {"attempt_id": a["id"], "question_id": a["question_ids"][0], "code": "x"}
    monkeypatch.setattr(settings, "llm_provider", "")
    assert me.post("/api/submissions/hint", json=work).status_code == 503
    monkeypatch.setattr(settings, "assessment_minutes", 0)
    assert me.post("/api/submissions", json=work).status_code == 409
    assert me.get(f"/api/assessments/{a['id']}").json()["finished_at"]
    bad = {"email": f"{name}@example.com", "password": "wrong-password"}
    codes = [me.post("/api/auth/login", json=bad).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]


def test_topic_groups_and_test_counts():
    me = register("g" + uuid4().hex[:8])
    seen = []
    for _ in range(3):
        a = me.post("/api/assessments", json={"language": "Rust", "level": 1}).json()
        assert all(len(set(a["question_ids"]) & group) == 1 for group in BLUEPRINT[1])
        seen += a["question_ids"]
        work = {"attempt_id": a["id"], "question_id": a["question_ids"][0], "code": "MOCK_PASS"}
        solved = me.post("/api/submissions", json=work).json()
        me.post(f"/api/assessments/{a['id']}/finish")
        result = me.get(f"/api/assessments/{a['id']}").json()
        assert result["tests_passed"] == solved["tests_total"] < result["tests_total"]
    assert len(set(seen)) == 15  # no repeats across three attempts


def test_practice():
    me = register("p" + uuid4().hex[:8])
    items = me.get("/api/practice?language=Python").json()
    assert len(items) == 15 and {q["level"] for q in items} == {1}
    work = {"question_id": items[0]["id"], "language": "Python", "code": "MOCK_PASS"}
    assert me.post("/api/practice/submit", json=work).json()["solved"]
    assert me.post("/api/practice/run", json={**work, "question_id": "i-gcd"}).status_code == 403
    assert me.get("/api/assessments").json() == []  # practice creates no attempt


def test_history_is_private():
    me, other = register("h" + uuid4().hex[:8]), register("h" + uuid4().hex[:8])
    work = {"question_id": "b-vowels", "language": "Python", "code": "MOCK_PASS"}
    me.post("/api/practice/submit", json=work)
    item = me.get("/api/history").json()[0]
    url = f"/api/history/{item['source']}/{item['id']}"
    assert me.get(url).json()["source_code"] == "MOCK_PASS"
    assert other.get(url).status_code == 404 and other.get("/api/history").json() == []


def test_custom_run():
    body = {"language": "Python", "code": "MOCK_PASS", "stdin": "5"}
    assert TestClient(app).post("/api/custom-run", json=body).status_code == 401
    me = register("c" + uuid4().hex[:8])
    assert me.post("/api/custom-run", json=body).status_code == 200
    assert me.post("/api/custom-run", json={**body, "stdin": "x" * 10001}).status_code == 422


def test_coach():
    me = register("k" + uuid4().hex[:8])
    work = {"question_id": "b-vowels", "language": "Python", "code": "wrong"}
    for _ in range(3):
        me.post("/api/practice/submit", json=work)
    data = me.get("/api/coach?language=Python").json()
    assert data["weak_topics"] == [{"topic": "strings", "attempts": 3, "failed": 3}]
    assert "b-vowels" in [q["id"] for q in data["suggestions"]]
    assert sum(m["count"] for m in data["mistakes"]) == 3
    assert me.get("/api/coach?language=Java").json()["submissions"] == 0


def test_compare_languages():
    me, other = register("m" + uuid4().hex[:8]), register("m" + uuid4().hex[:8])
    for language in ("Python", "Java"):
        me.post("/api/practice/submit", json={"question_id": "b-vowels", "language": language,
                                              "code": f"MOCK_PASS {language}"})
    item = me.get("/api/compare").json()[0]
    assert item["solutions"] == {"Python": "MOCK_PASS Python", "Java": "MOCK_PASS Java"}
    assert other.get("/api/compare").json() == []

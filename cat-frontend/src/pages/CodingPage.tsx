import Editor from "@monaco-editor/react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import CustomInput from "../components/CustomInput";
import { useApp } from "../hooks/useApp";
import { api, type Attempt, type Question, type RunResult, type SubmitResult } from "../services/api";
import { load, save } from "../services/storage";
import type { Language } from "../types";
import { editor } from "../utils/templates";

export default function CodingPage() {
  const { level } = useParams();
  const { language } = useApp();
  // A new key gives each level and language a fresh workspace.
  return <Workspace key={`${level}-${language}`} level={Number(level)} language={language} />;
}

function Workspace({ level, language }: { level: number; language: Language }) {
  const navigate = useNavigate();
  const [attempt, setAttempt] = useState<Attempt>();
  const [questions, setQuestions] = useState<Question[]>([]);
  const [index, setIndex] = useState(0);
  const [code, setCode] = useState<Record<string, string>>({});
  const [runs, setRuns] = useState<RunResult[]>([]);
  const [verdict, setVerdict] = useState<SubmitResult>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [hint, setHint] = useState("");
  const [left, setLeft] = useState<number>();

  useEffect(() => {
    if (!attempt) return;
    const end = Date.now() + attempt.seconds_left * 1000;
    const tick = () => setLeft(Math.max(0, Math.round((end - Date.now()) / 1000)));
    tick();
    const timer = setInterval(tick, 1000);
    return () => clearInterval(timer);
  }, [attempt?.id]);

  useEffect(() => {
    if (left !== 0 || !attempt) return;
    api.finish(attempt.id).then(() => navigate(`/results/${attempt.id}`)).catch((e: Error) => setError(e.message));
  }, [left]);

  useEffect(() => {
    api.start(language, level).then(async (a) => {
      const list = await Promise.all(a.question_ids.map((id) => api.question(id, language)));
      setCode(load(`cat.draft.${a.id}`, {}));
      setQuestions(list);
      setAttempt(a);
    }).catch((e: Error) => setError(e.message));
  }, [language, level]);

  const question = questions[index];
  if (!attempt || !question)
    return <p role="status">{error || "Loading assessment…"} {error && <Link className="underline" to="/levels">Back to levels</Link>}</p>;

  const source = code[question.id] ?? editor[language].starter;
  const work = { attempt_id: attempt.id, question_id: question.id, code: source };

  function edit(value: string) {
    const next = { ...code, [question.id]: value };
    setCode(next);
    save(`cat.draft.${attempt!.id}`, next);
  }
  function clearOutput() { setHint(""); setRuns([]); setVerdict(undefined); setError(""); }
  async function act(task: () => Promise<void>) {
    clearOutput();
    setBusy(true);
    try { await task(); } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  const run = () => act(async () => setRuns(await api.run(work)));
  const askHint = () => act(async () => setHint((await api.hint(work)).hint));
  const submit = () => act(async () => {
    const result = await api.submit(work);
    setVerdict(result);
    setAttempt((a) => a && { ...a, results: { ...a.results, [work.question_id]: a.results[work.question_id] || result.solved } });
  });
  const finish = () => act(async () => {
    await api.finish(attempt.id);
    navigate(`/results/${attempt.id}`);
  });

  return (
    <div className="lg:relative lg:left-1/2 lg:w-[94vw] lg:-translate-x-1/2">
      <nav className="mb-3 flex flex-wrap gap-2">
        {questions.map((q, i) => (
          <button key={q.id} disabled={busy} onClick={() => { setIndex(i); clearOutput(); }}
            className={`rounded-md border px-3 py-1 ${i === index ? "bg-ink text-white" : "bg-white"}`}>
            Question {i + 1}{attempt.results[q.id] ? " ✓" : ""}
          </button>
        ))}
        {left !== undefined && (
          <span role="timer" className="ml-auto self-center font-bold">
            Time left {Math.floor(left / 60)}:{String(left % 60).padStart(2, "0")}
          </span>
        )}
        <button className="btn" disabled={busy} onClick={() => (confirming ? finish() : setConfirming(true))}>
          {confirming ? "Click again to finish" : "Finish assessment"}
        </button>
      </nav>
      <div className="grid gap-3 lg:grid-cols-2">
        <section className="card space-y-4 lg:max-h-[80vh] lg:overflow-y-auto">
          <h1 className="text-xl font-bold">{question.title}</h1>
          <p>{question.description}</p>
          {([["Input format", question.input_format], ["Output format", question.output_format], ["Constraints", question.constraints]]).map(([title, text]) => (
            <div key={title}><h2 className="font-bold">{title}</h2><p>{text}</p></div>
          ))}
          {question.sample_tests.map((t, i) => (
            <div key={i}>
              <h2 className="font-bold">Sample input</h2><pre className="overflow-x-auto rounded bg-paper p-2">{t.input}</pre>
              <h2 className="font-bold">Sample output</h2><pre className="overflow-x-auto rounded bg-paper p-2">{t.output}</pre>
            </div>
          ))}
        </section>
        <section className="min-w-0 space-y-3 rounded-lg bg-slate-900 p-3 text-slate-100">
          <p className="text-sm">{language} (change it in the header)</p>
          <Editor height="420px" theme="vs-dark" path={`${attempt.id}-${question.id}`} language={editor[language].id}
            value={source} onChange={(v) => edit(v ?? "")} options={{ minimap: { enabled: false }, automaticLayout: true }} />
          <div className="flex flex-wrap gap-2">
            {([["Run code", run], ["Submit code", submit], ["Get hint", askHint], ["Reset code", () => edit(editor[language].starter)]] as const).map(([label, action]) => (
              <button key={label} disabled={busy} onClick={action} className={`rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 ${label === "Submit code" ? "bg-pass" : "bg-slate-700"}`}>{label}</button>
            ))}
          </div>
          <div aria-live="polite" className="max-h-72 space-y-2 overflow-auto rounded bg-black p-3 font-mono text-sm">
            {busy && <p>Working…</p>}
            {!busy && !error && !verdict && !hint && !runs.length && <p>Run or submit to see output.</p>}
            {error && <p className="text-red-300">{error}</p>}
            {hint && <p className="whitespace-pre-wrap">AI hint (may be wrong): {hint}</p>}
            {runs.map((r, i) => (
              <pre key={i} className="whitespace-pre-wrap">
                {`Sample ${i + 1}: ${r.passed ? "Passed" : "Failed"} (${r.status})\nExpected: ${r.expected}\nOutput: ${r.stdout}\n${r.compile_output}${r.stderr}`}
                {r.time && `Time: ${r.time}s  Memory: ${r.memory_kb} KB`}
                {r.status === "Simulated" && "\nSimulation only: your code was not run."}
              </pre>
            ))}
            {verdict && (
              <pre className="whitespace-pre-wrap">
                {`${verdict.solved ? "Solved" : "Not solved"} (${verdict.status})\nHidden tests passed: ${verdict.tests_passed} of ${verdict.tests_total}\n${verdict.compile_output}`}
                {verdict.simulated && "\nSimulation only: your code was not run."}
              </pre>
            )}
          </div>
          <CustomInput key={question.id} language={language} code={source} />
        </section>
      </div>
    </div>
  );
}

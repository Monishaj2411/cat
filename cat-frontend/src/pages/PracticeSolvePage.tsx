import Editor from "@monaco-editor/react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import CustomInput from "../components/CustomInput";
import { useApp } from "../hooks/useApp";
import { api, type Question } from "../services/api";
import { load, save } from "../services/storage";
import type { Language } from "../types";
import { editor } from "../utils/templates";

export default function PracticeSolvePage() {
  const { id } = useParams();
  const { language, user } = useApp();
  return <Solve key={`${id}-${language}`} id={id!} language={language} draft={`cat.practice.${user?.email}.${id}.${language}`} />;
}

function Solve({ id, language, draft }: { id: string; language: Language; draft: string }) {
  const [question, setQuestion] = useState<Question>();
  const [code, setCode] = useState(() => load(draft, editor[language].starter));
  const [output, setOutput] = useState("Run or submit to see output.");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.question(id, language).then(setQuestion).catch((e: Error) => setError(e.message));
  }, [id, language]);

  const back = <Link className="underline" to="/practice">Back to practice</Link>;
  if (!question) return <p role="status">{error || "Loading question…"} {back}</p>;

  function edit(value: string) { setCode(value); save(draft, value); }
  async function act(task: () => Promise<string>) {
    setBusy(true); setOutput("Working…");
    try { setOutput(await task()); } catch (e) { setOutput((e as Error).message); } finally { setBusy(false); }
  }
  const work = { question_id: id, language, code };
  const run = () => act(async () => (await api.practiceRun(work)).map((r, i) =>
    `Sample ${i + 1}: ${r.status}\nExpected: ${r.expected}\nOutput: ${r.stdout}\n${r.compile_output}${r.stderr}`).join("\n"));
  const submit = () => act(async () => {
    const r = await api.practiceSubmit(work);
    return `${r.solved ? "Solved" : "Not solved"} (${r.status})\nHidden tests passed: ${r.tests_passed} of ${r.tests_total}\n${r.compile_output}`;
  });

  return (
    <div className="space-y-3">
      {back}
      <div className="grid gap-3 lg:grid-cols-2">
        <section className="card space-y-3">
          <h1 className="text-xl font-bold">{question.title}</h1>
          <p>{question.description}</p>
          {[["Input format", question.input_format], ["Output format", question.output_format], ["Constraints", question.constraints]].map(([title, text]) => (
            <div key={title}><h2 className="font-bold">{title}</h2><p>{text}</p></div>
          ))}
          {question.sample_tests.map((t, i) => (
            <pre key={i} className="overflow-x-auto rounded bg-paper p-2">{`Sample input\n${t.input}\n\nSample output\n${t.output}`}</pre>
          ))}
        </section>
        <section className="min-w-0 space-y-3 rounded-xl bg-slate-900 p-3 text-slate-100">
          <Editor height="420px" theme="vs-dark" path={`practice-${id}-${language}`} language={editor[language].id}
            value={code} onChange={(v) => edit(v ?? "")} options={{ minimap: { enabled: false }, automaticLayout: true }} />
          <div className="flex flex-wrap gap-2">
            <button disabled={busy} onClick={run} className="rounded-lg bg-slate-700 px-4 py-2 disabled:opacity-50">Run code</button>
            <button disabled={busy} onClick={submit} className="rounded-lg bg-pass px-4 py-2 disabled:opacity-50">Submit code</button>
            <button disabled={busy} onClick={() => edit(editor[language].starter)} className="rounded-lg bg-slate-700 px-4 py-2 disabled:opacity-50">Reset code</button>
          </div>
          <pre aria-live="polite" className="max-h-72 overflow-auto whitespace-pre-wrap rounded bg-black p-3 text-sm">{output}</pre>
          <CustomInput language={language} code={code} />
        </section>
      </div>
    </div>
  );
}

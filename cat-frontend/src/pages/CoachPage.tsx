import { useEffect, useState } from "react";
import { Link } from "react-router";
import { useApp } from "../hooks/useApp";
import { api, type Coach } from "../services/api";

export default function CoachPage() {
  const { language } = useApp();
  const [result, setResult] = useState<{ language: string; data: Coach }>();
  const [error, setError] = useState("");

  useEffect(() => {
    let current = true;
    setError("");
    api.coach(language)
      .then((data) => { if (current) setResult({ language, data }); })
      .catch((e: Error) => { if (current) setError(e.message); });
    return () => { current = false; };
  }, [language]);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (result?.language !== language) return <p role="status">Studying your submissions…</p>;
  const { data } = result;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Your {language} coach</h1>
      <p className="text-slate-600">Based on {data.submissions} submissions from assessments and practice.</p>
      <section className="card">
        <h2 className="mb-2 font-bold">Weak topics</h2>
        {!data.weak_topics.length && <p>No weak topic found yet. A topic needs at least 3 submissions, with 1 or more failed.</p>}
        {data.weak_topics.map((t) => (
          <p key={t.topic} className="capitalize">{t.topic}: {t.failed} of {t.attempts} submissions failed</p>
        ))}
      </section>
      <section className="card">
        <h2 className="mb-2 font-bold">Practise next</h2>
        {!data.suggestions.length && <p>No suggestions yet. <Link className="underline" to="/practice">Browse practice questions</Link></p>}
        <ul className="space-y-2">
          {data.suggestions.map((q) => (
            <li key={q.id} className="flex flex-wrap items-center gap-3">
              <span className="mr-auto">{q.title} <span className="text-sm capitalize text-slate-600">({q.topic})</span></span>
              <Link className="btn" to={`/practice/${q.id}`}>Solve</Link>
            </li>
          ))}
        </ul>
      </section>
      <section className="card">
        <h2 className="mb-2 font-bold">Common mistakes</h2>
        {!data.mistakes.length && <p>No failed submissions recorded.</p>}
        {data.mistakes.map((m) => <p key={m.status}>{m.status}: {m.count}</p>)}
      </section>
    </div>
  );
}

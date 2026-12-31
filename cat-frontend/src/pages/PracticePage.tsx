import { useEffect, useState } from "react";
import { Link } from "react-router";
import { useApp } from "../hooks/useApp";
import { levels } from "../mocks/data";
import { api, type PracticeItem } from "../services/api";

export default function PracticePage() {
  const { language } = useApp();
  const [items, setItems] = useState<PracticeItem[]>();
  const [level, setLevel] = useState(0);
  const [topic, setTopic] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let current = true;
    setItems(undefined); setError(""); setLevel(0); setTopic("");
    api.practiceList(language)
      .then((list) => { if (current) setItems(list); })
      .catch((e: Error) => { if (current) setError(e.message); });
    return () => { current = false; };
  }, [language]);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!items) return <p role="status">Loading questions…</p>;
  const shown = items.filter((q) => (!level || q.level === level) && (!topic || q.topic === topic));

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">{language} practice</h1>
      <div className="flex flex-wrap gap-3">
        <select aria-label="Difficulty" className="field max-w-48" value={level} onChange={(e) => setLevel(Number(e.target.value))}>
          <option value={0}>All unlocked levels</option>
          {levels.map((l) => <option key={l.id} value={l.id}>{l.name}</option>)}
        </select>
        <select aria-label="Topic" className="field max-w-48 capitalize" value={topic} onChange={(e) => setTopic(e.target.value)}>
          <option value="">All topics</option>
          {[...new Set(items.map((q) => q.topic))].sort().map((t) => <option key={t}>{t}</option>)}
        </select>
      </div>
      <p className="text-sm text-slate-600">Practice doesn’t change your score. Pass assessments to unlock more questions.</p>
      {!shown.length && <p>No questions match these filters.</p>}
      <ul className="card divide-y divide-slate-200">
        {shown.map((q) => (
          <li key={q.id} className="flex flex-wrap items-center gap-3 py-3">
            <span className="mr-auto font-medium">{q.title}</span>
            <span className="text-sm capitalize text-slate-600">{q.topic}, {levels[q.level - 1].name}</span>
            <Link className="btn" to={`/practice/${q.id}`}>Solve</Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

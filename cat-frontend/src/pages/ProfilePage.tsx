import { useEffect, useState } from "react";
import { Link } from "react-router";
import { Award } from "lucide-react";
import { useApp } from "../hooks/useApp";
import { levels } from "../mocks/data";
import { api, type Attempt, type Dashboard } from "../services/api";

export default function ProfilePage() {
  const { user, language } = useApp();
  const [data, setData] = useState<{ dash: Dashboard; history: Attempt[] }>();
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.dashboard(language), api.history()])
      .then(([dash, history]) => setData({ dash, history }))
      .catch((e: Error) => setError(e.message));
  }, [language]);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!data) return <p role="status">Loading profile…</p>;

  const finished = data.history.filter((a) => a.finished_at).reverse();
  const used = [...new Set(data.history.map((a) => a.language))];
  const achievements = [
    { name: "First assessment", earned: finished.length > 0 },
    { name: "First pass", earned: finished.some((a) => a.passed) },
    { name: "Perfect score", earned: finished.some((a) => a.percentage === 100) },
    { name: "Advanced passed", earned: finished.some((a) => a.passed && a.level === 3) },
    { name: "Passed in two languages", earned: new Set(finished.filter((a) => a.passed).map((a) => a.language)).size >= 2 },
  ];

  return (
    <div className="space-y-4">
      <section className="rounded-lg bg-white p-4">
        <h1 className="text-2xl font-bold">{user?.username}</h1>
        <p>{user?.email}</p>
        <p>Languages: {used.join(", ") || "none yet"}</p>
        <label className="mt-3 block">Overall progress: {Math.round(data.dash.overall_progress)}%
          <progress className="block w-full" max={100} value={data.dash.overall_progress} />
        </label>
      </section>
      <section className="rounded-lg bg-white p-4">
        <h2 className="mb-2 font-bold">Achievements</h2>
        <ul className="flex flex-wrap gap-2">
          {achievements.map((a) => (
            <li key={a.name} className={`flex items-center gap-1 rounded-md border px-3 py-1 ${a.earned ? "border-pass text-pass" : "border-dashed text-slate-500"}`}>
              <Award size={16} aria-hidden /> {a.name} ({a.earned ? "earned" : "locked"})
            </li>
          ))}
        </ul>
      </section>
      <section className="rounded-lg bg-white p-4">
        <h2 className="mb-2 font-bold">Assessment history</h2>
        {!finished.length && <p>No finished assessments yet.</p>}
        <ul className="divide-y divide-slate-200">
          {finished.map((a) => (
            <li key={a.id} className="flex flex-wrap justify-between gap-2 py-2">
              <span>{a.language}, {levels[a.level - 1].name}</span>
              <span>{Math.round(a.percentage ?? 0)}%, {a.passed ? "passed" : "not passed"}</span>
              <time>{new Date(a.finished_at!).toLocaleString()}</time>
              <Link className="underline" to={`/results/${a.id}`}>View result</Link>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

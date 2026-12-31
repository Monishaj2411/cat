import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import LevelCard from "../components/LevelCard";
import { useApp } from "../hooks/useApp";
import { levels } from "../mocks/data";
import { api, type Dashboard, type LevelProgress } from "../services/api";

export default function DashboardPage() {
  const { language, user } = useApp();
  const [result, setResult] = useState<{ language: string; data: Dashboard; rows: LevelProgress[] }>();
  const [error, setError] = useState("");

  useEffect(() => {
    let current = true; // ignores a slow reply for a previously selected language
    setError("");
    Promise.all([api.dashboard(language), api.progress(language)])
      .then(([data, rows]) => { if (current) setResult({ language, data, rows }); })
      .catch((e: Error) => { if (current) setError(e.message); });
    return () => { current = false; };
  }, [language]);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (result?.language !== language) return <p role="status">Loading dashboard…</p>;
  const { data, rows } = result;
  const s = data.stats;

  const tiles = [
    ["Overall progress", `${Math.round(data.overall_progress)}%`],
    ["Assessments taken", s.assessments_taken],
    ["Current level", levels[s.current_level - 1].name],
    ["Latest score", data.latest_result ? `${Math.round(data.latest_result.percentage ?? 0)}%` : "None yet"],
    ["Questions attempted", s.questions_attempted],
    ["Questions solved correctly", s.problems_solved],
    ["Success rate", `${Math.round(s.accuracy)}%`],
    [`${language} rank`, data.leaderboard_position ?? "Unranked"],
  ];
  const charts = [
    { title: `Best ${language} score by level (%)`, max: 100,
      points: levels.map((l) => ({ name: l.name, value: rows.find((r) => r.level === l.id)?.best_percentage ?? 0 })) },
    { title: "Problems solved by language", max: undefined,
      points: Object.entries(data.languages).map(([name, v]) => ({ name, value: v.problems_solved })) },
  ];

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">Welcome, {data.username}</h1>
        <p className="text-slate-600">{user?.email}. Selected language: {language}.</p>
      </header>
      <dl className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {tiles.map(([label, value]) => (
          <div key={label} className="card">
            <dt className="text-sm text-slate-600">{label}</dt>
            <dd className="text-2xl font-bold">{value}</dd>
          </div>
        ))}
      </dl>
      <h2 className="text-lg font-bold">Your levels</h2>
      <div className="grid gap-4 md:grid-cols-3">
        {levels.map((level) => {
          const row = rows.find((r) => r.level === level.id);
          return <LevelCard key={level.id} level={level} unlocked={!!row?.unlocked} score={row?.best_percentage ?? undefined} />;
        })}
      </div>
      <div className="grid gap-3 md:grid-cols-2">
        {charts.map((chart) => (
          <section key={chart.title} className="card min-w-0">
            <h2 className="mb-2 font-bold">{chart.title}</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={chart.points}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" fontSize={12} />
                <YAxis width={32} allowDecimals={false} domain={[0, chart.max ?? "auto"]} />
                <Tooltip />
                <Bar dataKey="value" name="Value" fill="#14764c" />
              </BarChart>
            </ResponsiveContainer>
          </section>
        ))}
      </div>
      <section className="card">
        <h2 className="mb-2 font-bold">Recent submissions</h2>
        {!data.recent_submissions.length && <p>No submissions yet. Start a level to make your first one.</p>}
        <ul className="divide-y divide-slate-200">
          {data.recent_submissions.map((r, i) => (
            <li key={i} className="flex flex-wrap justify-between gap-2 py-2">
              <span className="capitalize">{r.question_id.slice(2).replace(/-/g, " ")} ({r.language})</span>
              <span className={r.solved ? "text-pass" : "text-red-700"}>{r.solved ? "Solved" : "Not solved"}</span>
              <time className="text-sm text-slate-600">{new Date(r.submitted_at).toLocaleString()}</time>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

import { useEffect, useState } from "react";
import { useApp } from "../hooks/useApp";
import { levels } from "../mocks/data";
import { api, type Leader } from "../services/api";
import { LANGUAGES, type Language } from "../types";

export default function LeaderboardPage() {
  const { language } = useApp();
  const [selected, setSelected] = useState<Language>(language);
  const [result, setResult] = useState<{ language: Language; rows: Leader[] }>();
  const [error, setError] = useState("");

  useEffect(() => {
    let current = true;
    setError("");
    api.leaderboard(selected)
      .then((rows) => { if (current) setResult({ language: selected, rows }); })
      .catch((e: Error) => { if (current) setError(e.message); });
    return () => { current = false; };
  }, [selected]);

  const rows = result?.language === selected ? result.rows : undefined;
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">{selected} leaderboard</h1>
      <div className="flex gap-2">
        {LANGUAGES.map((l) => (
          <button key={l} onClick={() => setSelected(l)} aria-pressed={l === selected}
            className={`rounded-md border px-3 py-1 ${l === selected ? "bg-ink text-white" : "bg-white"}`}>{l}</button>
        ))}
      </div>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {!error && !rows && <p role="status">Loading…</p>}
      {!error && rows?.length === 0 && <p>No rankings yet. Finish a {selected} assessment to appear here.</p>}
      {!error && !!rows?.length && (
        <div className="overflow-x-auto rounded-lg bg-white">
          <table className="w-full text-left">
            <thead>
              <tr className="border-b">
                {["Rank", "Username", "Score", "Solved", "Accuracy", "Level"].map((h) => <th key={h} className="p-3">{h}</th>)}
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.rank} className={`border-b ${r.is_me ? "bg-amber-100 font-bold" : ""}`}>
                  <td className="p-3">{r.rank}</td>
                  <td className="p-3">{r.username}{r.is_me && " (you)"}</td>
                  <td className="p-3">{r.score}</td>
                  <td className="p-3">{r.problems_solved}</td>
                  <td className="p-3">{Math.round(r.accuracy)}%</td>
                  <td className="p-3">{levels[r.current_level - 1].name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

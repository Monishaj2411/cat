import { useEffect, useState } from "react";
import { Link } from "react-router";
import { api, type Comparison } from "../services/api";
import { LANGUAGES } from "../types";

export default function ComparePage() {
  const [items, setItems] = useState<Comparison[]>();
  const [selected, setSelected] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api.compare().then(setItems).catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!items) return <p role="status">Loading your solutions…</p>;
  const item = items.find((i) => i.id === selected) ?? items[0];
  if (!item) return <p>No correct solutions yet. <Link className="underline" to="/practice">Solve a practice question</Link></p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Compare your solutions</h1>
      <select aria-label="Question" className="field max-w-md" value={item.id} onChange={(e) => setSelected(e.target.value)}>
        {items.map((i) => (
          <option key={i.id} value={i.id}>{i.title} ({Object.keys(i.solutions).length} of 4 languages)</option>
        ))}
      </select>
      <div className="grid gap-4 lg:grid-cols-2">
        {LANGUAGES.map((language) => {
          const code = item.solutions[language];
          const lines = code?.split("\n").filter((line) => line.trim()).length;
          return (
            <section key={language} className="card min-w-0">
              <h2 className="mb-2 font-bold">{language}{lines !== undefined && ` (${lines} ${lines === 1 ? "line" : "lines"})`}</h2>
              {code === undefined ? (
                <p className="text-slate-600">Not solved in {language} yet. Choose it in the header, then <Link className="underline" to={`/practice/${item.id}`}>solve this question</Link>.</p>
              ) : (
                <pre className="max-h-96 overflow-auto rounded-lg bg-slate-900 p-3 text-sm text-slate-100">{code}</pre>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
}

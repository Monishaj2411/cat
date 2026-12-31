import { useEffect, useState } from "react";
import { Link } from "react-router";
import { api, type HistoryItem } from "../services/api";

export default function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>();
  const [open, setOpen] = useState<{ id: string; code: string }>();
  const [error, setError] = useState("");

  useEffect(() => {
    api.history_list().then(setItems).catch((e: Error) => setError(e.message));
  }, []);

  async function toggle(item: HistoryItem) {
    if (open?.id === item.id) return setOpen(undefined);
    setError("");
    try {
      setOpen({ id: item.id, code: (await api.submissionCode(item.source, item.id)).source_code });
    } catch (e) {
      setError((e as Error).message);
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Submission history</h1>
        <Link className="btn" to="/compare">Compare languages</Link>
      </div>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {!items && !error && <p role="status">Loading…</p>}
      {items?.length === 0 && <p>No submissions yet. Solve a question to see it here.</p>}
      {!!items?.length && (
        <ul className="card divide-y divide-slate-200">
          {items.map((i) => (
            <li key={i.id} className="py-3">
              <div className="flex flex-wrap items-center gap-3">
                <span className="mr-auto font-medium">{i.title}</span>
                <span className="text-sm text-slate-600">{i.language}, {i.source}</span>
                <span className={i.tests_passed === i.tests_total ? "text-pass" : "text-red-700"}>
                  {i.status} ({i.tests_passed}/{i.tests_total})
                </span>
                <time className="text-sm text-slate-600">{new Date(i.submitted_at).toLocaleString()}</time>
                <button className="btn" aria-expanded={open?.id === i.id} onClick={() => toggle(i)}>
                  {open?.id === i.id ? "Hide code" : "View code"}
                </button>
              </div>
              {open?.id === i.id && <pre className="mt-2 overflow-x-auto rounded-lg bg-slate-900 p-3 text-sm text-slate-100">{open.code}</pre>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

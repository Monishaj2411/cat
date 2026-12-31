import { Link } from "react-router";
import { CheckCircle2, Lock } from "lucide-react";
import type { Level } from "../types";
import { passed } from "../utils/progress";

export default function LevelCard({ level, score, unlocked }: { level: Level; score?: number; unlocked: boolean }) {
  const status = !unlocked ? "Locked" : passed(score) ? "Passed" : "Open";
  const badge = { Locked: "bg-slate-200 text-slate-600", Passed: "bg-emerald-100 text-pass", Open: "bg-amber-100 text-amber-800" }[status];

  return (
    <article className={`card flex flex-col gap-3 ${unlocked ? "" : "opacity-70"}`}>
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold">{level.name}</h2>
        <span className={`flex items-center gap-1 rounded-full px-3 py-1 text-xs font-bold ${badge}`}>
          {status === "Locked" && <Lock size={12} aria-hidden />}
          {status === "Passed" && <CheckCircle2 size={12} aria-hidden />}
          {status}
        </span>
      </div>
      <p className="grow text-sm text-slate-600">{level.description}</p>
      <div>
        <p className="mb-1 text-sm">Best score: {score === undefined ? "none" : `${Math.round(score)}%`}</p>
        <div className="h-2 rounded-full bg-slate-200">
          <div className={`h-full rounded-full ${passed(score) ? "bg-pass" : "bg-amber-500"}`} style={{ width: `${score ?? 0}%` }} />
        </div>
      </div>
      {unlocked ? <Link className="btn" to={`/assessment/${level.id}`}>Start or continue</Link>
        : <p className="py-2 text-center text-sm">Pass the previous level to unlock</p>}
    </article>
  );
}

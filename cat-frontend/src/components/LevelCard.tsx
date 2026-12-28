import { Link } from "react-router";
import { CheckCircle2, Lock } from "lucide-react";
import type { Level } from "../types";
import { passed } from "../utils/progress";

export default function LevelCard({ level, score, unlocked }: { level: Level; score?: number; unlocked: boolean }) {
  return (
    <article className={`rounded-xl border p-5 ${unlocked ? "border-slate-200 bg-white" : "border-dashed border-slate-400 bg-slate-100 text-slate-600"}`}>
      <h2 className="flex justify-between text-xl font-bold">
        {level.name}
        {!unlocked ? <Lock aria-label="Locked" /> : passed(score) && <CheckCircle2 aria-label="Passed" className="text-pass" />}
      </h2>
      <p className="mt-1">{level.description}</p>
      <p className="my-3 text-sm">Best score: {score === undefined ? "none" : `${Math.round(score)}%`}</p>
      {unlocked ? <Link className="btn inline-block" to={`/assessment/${level.id}`}>Start or continue</Link>
        : <p className="text-sm">Pass the previous level to unlock.</p>}
    </article>
  );
}

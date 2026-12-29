import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import { useApp } from "../hooks/useApp";
import { api, type Attempt } from "../services/api";

export default function ResultPage() {
  const { id } = useParams();
  const { setLanguage } = useApp();
  const [a, setAttempt] = useState<Attempt>();
  const [error, setError] = useState("");

  useEffect(() => {
    api.attempt(id!).then(setAttempt).catch((e: Error) => setError(e.message));
  }, [id]);

  if (!a) return <p role="status">{error || "Loading result…"}</p>;
  if (!a.finished_at) return <p>This assessment isn't finished yet. <Link className="underline" to={`/assessment/${a.level}`}>Continue it</Link></p>;

  const solved = a.question_ids.filter((q) => a.results[q]).length;
  const seconds = a.seconds_taken ?? 0;
  return (
    <section className="mx-auto max-w-md space-y-3 rounded-xl bg-white p-6">
      <h1 className={`text-3xl font-bold ${a.passed ? "text-pass" : "text-red-700"}`}>{a.passed ? "Passed" : "Not passed"}</h1>
      <p className="text-5xl font-bold">{Math.round(a.percentage ?? 0)}%</p>
      <p>{a.language}, level {a.level}. Pass mark: 70%.</p>
      <p>Questions solved: {solved}. Not solved: {a.question_ids.length - solved}.</p>
      <p>Test cases passed: {a.tests_passed ?? 0}. Failed or not run: {(a.tests_total ?? 0) - (a.tests_passed ?? 0)}.</p>
      <p>Time taken: {Math.floor(seconds / 60)} min {seconds % 60} s</p>
      <p>{a.level === 3 ? (a.passed ? "You completed the final level." : "Score 70% to complete the final level.")
        : a.passed ? "The next level is unlocked." : "This attempt did not unlock the next level."}</p>
      <div className="flex gap-3">
        <Link className="btn" to={`/assessment/${a.level}`} onClick={() => setLanguage(a.language)}>Retry</Link>
        <Link className="self-center underline" to="/levels">Back to levels</Link>
      </div>
    </section>
  );
}

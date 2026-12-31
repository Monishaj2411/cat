import { useEffect, useState } from "react";
import LevelCard from "../components/LevelCard";
import { useApp } from "../hooks/useApp";
import { levels } from "../mocks/data";
import { api, type LevelProgress } from "../services/api";

export default function LevelsPage() {
  const { language } = useApp();
  const [data, setData] = useState<{ language: string; rows: LevelProgress[] }>();
  const [error, setError] = useState("");

  useEffect(() => {
    setError("");
    api.progress(language).then((rows) => setData({ language, rows })).catch((e: Error) => setError(e.message));
  }, [language]);

  return (
    <>
      <h1 className="mb-5 text-2xl font-bold">Your {language} levels</h1>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {!error && data?.language !== language && <p role="status">Loading…</p>}
      {!error && data?.language === language && (
        <div className="grid gap-4 md:grid-cols-3">
          {levels.map((level) => {
            const row = data.rows.find((r) => r.level === level.id);
            return <LevelCard key={level.id} level={level} unlocked={!!row?.unlocked} score={row?.best_percentage ?? undefined} />;
          })}
        </div>
      )}
    </>
  );
}

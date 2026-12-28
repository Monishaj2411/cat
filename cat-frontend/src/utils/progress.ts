import type { LevelId, Progress, Language } from "../types";

export const PASS_MARK = 70;
export const passed = (score?: number) => score !== undefined && score >= PASS_MARK;

export const isUnlocked = (progress: Progress, language: Language, level: LevelId) =>
  level === 1 || passed(progress[language][(level - 1) as LevelId]);

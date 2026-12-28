export const LANGUAGES = ["Python", "Java", "C++", "Rust"] as const;
export type Language = (typeof LANGUAGES)[number];
export type LevelId = 1 | 2 | 3;

export interface User { username: string; email: string }
export interface Level { id: LevelId; name: string; description: string; questionCount: number }
/** Best score (0-100) for each attempted level, stored per language. */
export type Progress = Record<Language, Partial<Record<LevelId, number>>>;

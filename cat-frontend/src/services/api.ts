import type { Language, LevelId, User } from "../types";

const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(BASE + path, {
      method, credentials: "include",
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Can't reach the server. Check that the backend is running.");
  }
  if (!res.ok) {
    const detail = (await res.json().catch(() => null))?.detail;
    throw new Error(typeof detail === "string" ? detail : "Check your details and try again.");
  }
  return (res.status === 204 ? undefined : await res.json()) as T;
}

export interface Attempt {
  id: string; language: Language; level: LevelId; question_ids: string[];
  results: Record<string, boolean>; percentage: number | null; passed: boolean | null;
  seconds_taken: number | null; seconds_left: number; tests_passed?: number; tests_total?: number; finished_at: string | null;
}
export interface Question {
  id: string; title: string; description: string; input_format: string; output_format: string;
  constraints: string; sample_tests: { input: string; output: string }[];
}
export interface RunResult {
  status: string; stdout: string; stderr: string; compile_output: string;
  time: string | null; memory_kb: number | null; input: string; expected: string; passed: boolean;
}
export interface SubmitResult {
  status: string; tests_passed: number; tests_total: number; solved: boolean;
  compile_output: string; simulated: boolean;
}
export interface LevelProgress { level: LevelId; unlocked: boolean; best_percentage: number | null }

export interface Dashboard {
  username: string; overall_progress: number; leaderboard_position: number | null;
  stats: Stats; languages: Record<Language, Stats>; latest_result: Attempt | null;
  recent_submissions: { question_id: string; language: Language; solved: boolean; submitted_at: string }[];
}
interface Stats { assessments_taken: number; problems_solved: number; questions_attempted: number; accuracy: number; current_level: LevelId }

export interface Leader {
  rank: number; username: string; score: number; problems_solved: number;
  accuracy: number; current_level: LevelId; is_me: boolean;
}

export interface PracticeItem { id: string; title: string; topic: string; level: LevelId }
type PracticeWork = { question_id: string; language: Language; code: string };

export interface HistoryItem {
  id: string; source: string; title: string; language: Language; status: string;
  tests_passed: number; tests_total: number; submitted_at: string;
}

export interface Coach {
  submissions: number;
  weak_topics: { topic: string; attempts: number; failed: number }[];
  suggestions: { id: string; title: string; topic: string }[];
  mistakes: { status: string; count: number }[];
}

export interface Comparison { id: string; title: string; solutions: Partial<Record<Language, string>> }

const lang = (l: Language) => encodeURIComponent(l);
type Work = { attempt_id: string; question_id: string; code: string };

export const api = {
  me: () => request<User>("/api/auth/me"),
  login: (email: string, password: string) => request<User>("/api/auth/login", "POST", { email, password }),
  register: (username: string, email: string, password: string) =>
    request<User>("/api/auth/register", "POST", { username, email, password }),
  rename: (username: string) => request<User>("/api/auth/me", "PATCH", { username }),
  activity: () => request<{ type: string; description: string; created_at: string }[]>("/api/users/me/activity"),
  logout: () => request<void>("/api/auth/logout", "POST"),
  dashboard: (l: Language) => request<Dashboard>(`/api/dashboard?language=${lang(l)}`),
  history: () => request<Attempt[]>("/api/assessments"),
  leaderboard: (l: Language) => request<Leader[]>(`/api/leaderboards/${l === "C++" ? "cpp" : l.toLowerCase()}`),
  practiceList: (l: Language) => request<PracticeItem[]>(`/api/practice?language=${lang(l)}`),
  practiceRun: (work: PracticeWork) => request<RunResult[]>("/api/practice/run", "POST", work),
  practiceSubmit: (work: PracticeWork) => request<SubmitResult>("/api/practice/submit", "POST", work),
  history_list: () => request<HistoryItem[]>("/api/history"),
  submissionCode: (source: string, id: string) => request<{ source_code: string }>(`/api/history/${source}/${id}`),
  customRun: (work: { language: Language; code: string; stdin: string }) =>
    request<RunResult>("/api/custom-run", "POST", work),
  coach: (l: Language) => request<Coach>(`/api/coach?language=${lang(l)}`),
  compare: () => request<Comparison[]>("/api/compare"),
  progress: (l: Language) => request<LevelProgress[]>(`/api/users/me/progress?language=${lang(l)}`),
  start: (language: Language, level: number) => request<Attempt>("/api/assessments", "POST", { language, level }),
  attempt: (id: string) => request<Attempt>(`/api/assessments/${id}`),
  finish: (id: string) => request<Attempt>(`/api/assessments/${id}/finish`, "POST"),
  question: (id: string, l: Language) => request<Question>(`/api/questions/${id}?language=${lang(l)}`),
  run: (work: Work) => request<RunResult[]>("/api/submissions/run", "POST", work),
  hint: (work: Work) => request<{ hint: string }>("/api/submissions/hint", "POST", work),
  submit: (work: Work) => request<SubmitResult>("/api/submissions", "POST", work),
};

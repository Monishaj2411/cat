import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { initialProgress } from "../mocks/data";
import { api } from "../services/api";
import { load, save } from "../services/storage";
import type { Language, LevelId, Progress, User } from "../types";

interface AppState {
  user: User | null;
  language: Language;
  progress: Progress;
  signIn: (user: User) => void;
  signOut: () => void;
  setLanguage: (language: Language) => void;
  recordScore: (level: LevelId, score: number) => void;
}

const AppContext = createContext<AppState | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(true);
  const [language, setLanguage] = useState<Language>(() => load("cat.language", "Python"));
  const [progress, setProgress] = useState<Progress>(() => load("cat.progress", initialProgress));

  useEffect(() => {
    api.me().then(setUser).catch(() => setUser(null)).finally(() => setChecking(false));
  }, []);

  const signOut = async () => {
    try {
      await api.logout();
      setUser(null);
    } catch (e) {
      // An expired session is already logged out; otherwise tell the user.
      if ((e as Error).message === "Please log in again.") setUser(null);
      else window.alert((e as Error).message);
    }
  };
  useEffect(() => save("cat.language", language), [language]);
  useEffect(() => save("cat.progress", progress), [progress]);

  // Keeps the best score, so a weak retry never locks a level again.
  const recordScore = (level: LevelId, score: number) =>
    setProgress((p) => ({
      ...p,
      [language]: { ...p[language], [level]: Math.max(score, p[language][level] ?? 0) },
    }));

  if (checking) return <p className="p-6">Loading…</p>;

  return (
    <AppContext.Provider value={{ user, language, progress, signIn: setUser, signOut, setLanguage, recordScore }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) throw new Error("useApp must be used inside AppProvider");
  return context;
}

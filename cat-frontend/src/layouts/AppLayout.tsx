import { NavLink, Navigate, Outlet } from "react-router";
import { LogOut } from "lucide-react";
import { useApp } from "../hooks/useApp";
import { LANGUAGES, type Language } from "../types";

export default function AppLayout() {
  const { user, language, setLanguage, signOut } = useApp();
  if (!user) return <Navigate to="/login" replace />;

  return (
    <>
      <header className="flex flex-wrap items-center gap-4 bg-ink px-4 py-3 text-white">
        <strong className="text-lg">CAT</strong>
        <nav className="mr-auto flex gap-3 text-sm">
          <NavLink to="/dashboard" className={({ isActive }) => (isActive ? "underline" : "")}>Dashboard</NavLink>
          <NavLink to="/levels" className={({ isActive }) => (isActive ? "underline" : "")}>Levels</NavLink>
          <NavLink to="/leaderboard" className={({ isActive }) => (isActive ? "underline" : "")}>Leaderboard</NavLink>
          <NavLink to="/profile" className={({ isActive }) => (isActive ? "underline" : "")}>Profile</NavLink>
        </nav>
        <label className="text-sm">Language{" "}
          <select value={language} onChange={(e) => setLanguage(e.target.value as Language)} className="rounded bg-white px-2 py-1 text-ink">
            {LANGUAGES.map((l) => <option key={l}>{l}</option>)}
          </select>
        </label>
        <span className="text-sm">{user.username}</span>
        <button onClick={signOut} className="flex items-center gap-1 text-sm"><LogOut size={16} /> Log out</button>
      </header>
      <main className="mx-auto max-w-5xl p-4 md:p-8"><Outlet /></main>
    </>
  );
}

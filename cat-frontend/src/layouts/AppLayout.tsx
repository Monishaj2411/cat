import { NavLink, Navigate, Outlet } from "react-router";
import { BookOpen, Code2, History, LayoutDashboard, LogOut, Target, Trophy, User } from "lucide-react";
import { useApp } from "../hooks/useApp";
import { LANGUAGES, type Language } from "../types";

const links = [
  { to: "/dashboard", label: "Dashboard", Icon: LayoutDashboard },
  { to: "/levels", label: "Levels", Icon: BookOpen },
  { to: "/practice", label: "Practice", Icon: Code2 },
  { to: "/coach", label: "Coach", Icon: Target },
  { to: "/history", label: "History", Icon: History },
  { to: "/leaderboard", label: "Leaderboard", Icon: Trophy },
  { to: "/profile", label: "Profile", Icon: User },
];

export default function AppLayout() {
  const { user, language, setLanguage, signOut } = useApp();
  if (!user) return <Navigate to="/login" replace />;

  return (
    <>
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
          <strong className="rounded-lg bg-ink px-3 py-1 text-lg text-white">CAT</strong>
          <nav className="order-last flex w-full gap-1 overflow-x-auto md:order-none md:w-auto">
            {links.map(({ to, label, Icon }) => (
              <NavLink key={to} to={to} className={({ isActive }) =>
                `flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium ${isActive ? "bg-ink text-white" : "text-slate-600 hover:bg-slate-100"}`}>
                <Icon size={16} aria-hidden /> {label}
              </NavLink>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-3 text-sm">
            <select aria-label="Programming language" value={language} onChange={(e) => setLanguage(e.target.value as Language)}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 font-medium">
              {LANGUAGES.map((l) => <option key={l}>{l}</option>)}
            </select>
            <span className="hidden text-slate-600 sm:inline">{user.username}</span>
            <button onClick={signOut} aria-label="Log out" title="Log out" className="rounded-lg p-2 hover:bg-slate-100"><LogOut size={18} /></button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6 md:py-8"><Outlet /></main>
    </>
  );
}

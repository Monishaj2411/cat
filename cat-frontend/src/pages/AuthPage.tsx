import { useState, type FormEvent } from "react";
import { Link, Navigate } from "react-router";
import { Eye, EyeOff } from "lucide-react";
import { useApp } from "../hooks/useApp";
import { api } from "../services/api";

export default function AuthPage({ mode }: { mode: "login" | "register" }) {
  const { user, signIn } = useApp();
  const [show, setShow] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const isRegister = mode === "register";

  if (user) return <Navigate to="/dashboard" replace />;

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const email = String(data.get("email")).trim();
    const password = String(data.get("password"));
    const username = isRegister ? String(data.get("username")).trim() : email.split("@")[0];
    if (isRegister && username.length < 3) return setError("Enter a username of at least 3 characters.");
    if (!/^\S+@\S+\.\S+$/.test(email)) return setError("Enter a valid email, such as name@example.com.");
    if (password.length < 8) return setError("Enter a password of at least 8 characters.");
    if (isRegister && password !== data.get("confirm")) return setError("The two passwords don't match.");
    setError("");
    setBusy(true);
    try {
      signIn(await (isRegister ? api.register(username, email, password) : api.login(email, password)));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center p-4">
      <form onSubmit={submit} noValidate className="w-full max-w-sm space-y-4 rounded-xl border border-slate-200 bg-white p-6">
        <h1 className="text-2xl font-bold">{isRegister ? "Create your CAT account" : "Log in to CAT"}</h1>
        {isRegister && <label className="block">Username<input name="username" className="field" autoComplete="username" /></label>}
        <label className="block">Email<input name="email" type="email" className="field" autoComplete="email" /></label>
        <label className="block">Password
          <span className="relative block">
            <input name="password" type={show ? "text" : "password"} className="field pr-10" autoComplete={isRegister ? "new-password" : "current-password"} />
            <button type="button" onClick={() => setShow(!show)} aria-label={show ? "Hide password" : "Show password"} className="absolute inset-y-0 right-3">
              {show ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </span>
        </label>
        {isRegister && <label className="block">Confirm password<input name="confirm" type={show ? "text" : "password"} className="field" autoComplete="new-password" /></label>}
        {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
        <button disabled={busy} className="btn w-full disabled:opacity-60">{busy ? "Please wait…" : isRegister ? "Create account" : "Log in"}</button>
        <p className="text-sm">
          {isRegister ? "Already registered? " : "New to CAT? "}
          <Link className="underline" to={isRegister ? "/login" : "/register"} onClick={() => setError("")}>
            {isRegister ? "Log in" : "Create an account"}
          </Link>
        </p>
      </form>
    </main>
  );
}

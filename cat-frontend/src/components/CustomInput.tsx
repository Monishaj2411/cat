import { useState } from "react";
import { api } from "../services/api";
import type { Language } from "../types";

export default function CustomInput({ language, code }: { language: Language; code: string }) {
  const [stdin, setStdin] = useState("");
  const [output, setOutput] = useState("");
  const [busy, setBusy] = useState(false);

  async function run() {
    setBusy(true);
    setOutput("Working…");
    try {
      const r = await api.customRun({ language, code, stdin });
      const note = r.status === "Simulated" ? "Simulation only: your code was not run." : "";
      setOutput(`${r.status}\n${r.stdout}${r.compile_output}${r.stderr}${note}`);
    } catch (e) {
      setOutput((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <details className="rounded-lg bg-slate-800 p-3 text-sm">
      <summary className="cursor-pointer font-medium">Custom input</summary>
      <textarea aria-label="Custom input" rows={4} maxLength={10000} value={stdin} onChange={(e) => setStdin(e.target.value)}
        placeholder="Type the input your program should read" className="mt-2 w-full rounded bg-black p-2 font-mono" />
      <button disabled={busy || !code} onClick={run} className="rounded-lg bg-slate-600 px-4 py-2 disabled:opacity-50">Run with this input</button>
      {output && <pre aria-live="polite" className="mt-2 max-h-48 overflow-auto whitespace-pre-wrap rounded bg-black p-2">{output}</pre>}
    </details>
  );
}

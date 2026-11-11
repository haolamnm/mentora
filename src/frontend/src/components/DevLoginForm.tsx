"use client";

import { useState } from "react";
import { useGo } from "@/lib/useGo";
import { Code } from "reicon-react";

const DEMO_ACCOUNTS = [
  { label: "Mentee", email: "minh.tran.demo@gmail.com", name: "Minh Tran" },
  { label: "Mentor", email: "linh.nguyen.demo@gmail.com", name: "Linh Nguyen" },
  { label: "Admin", email: "thao.le.admin@example.com", name: "Thao Le" },
  { label: "Suspended", email: "suspended.demo@example.com", name: "Sam Suspended" },
];

export default function DevLoginForm({ next }: { next: string | null }) {
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const go = useGo();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const res = await fetch("/api/auth/dev-login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, name: name || email.split("@")[0], next }),
      });
      const body = await res.json().catch(() => ({}));
      if (res.ok) {
        go(body.redirect_to);
        return;
      }
      if (body.code === "account_suspended") {
        go("/suspended");
        return;
      }
      setError(body.message ?? "Sign-in failed, please try again.");
    } catch {
      setError("Sign-in failed, please try again.");
    }
    setBusy(false);
  }

  return (
    <section
      aria-labelledby="dev-signin"
      className="mt-6 rounded-xl border border-dashed border-amber-400 bg-amber-50/60 p-4"
    >
      <div className="flex items-center gap-2">
        <Code size={16} className="text-amber-700" />
        <h2 id="dev-signin" className="text-xs font-black uppercase tracking-wider text-amber-800">
          Dev sign-in
        </h2>
        <span className="ml-auto text-[10px] font-bold text-amber-800 bg-white border border-amber-300 rounded px-1.5 py-0.5">
          AUTH_DEV_LOGIN_ENABLED
        </span>
      </div>
      <p className="mt-1 text-xs text-amber-900/80">
        Local development only. Uses the same account and session logic as Google sign-in.
      </p>

      <div className="mt-3 flex flex-wrap gap-1.5">
        {DEMO_ACCOUNTS.map((a) => (
          <button
            key={a.email}
            type="button"
            onClick={() => {
              setEmail(a.email);
              setName(a.name);
            }}
            className="text-[11px] font-semibold px-2 py-1 rounded-md border border-amber-300 bg-white text-amber-900 hover:bg-amber-100"
          >
            {a.label}
          </button>
        ))}
      </div>

      <form onSubmit={submit} className="mt-3 grid gap-2">
        <label className="grid gap-1 text-xs font-semibold text-slate-700">
          Email
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="new.learner@gmail.com"
            className="px-3 py-2 text-sm bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-amber-400"
          />
        </label>
        <label className="grid gap-1 text-xs font-semibold text-slate-700">
          Display name
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Minh Tran"
            className="px-3 py-2 text-sm bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-amber-400"
          />
        </label>
        {error && (
          <p role="alert" className="text-xs font-semibold text-red-700">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={busy}
          className="mt-1 py-2 rounded-lg bg-amber-500 hover:bg-amber-600 disabled:opacity-60 text-slate-950 text-sm font-bold"
        >
          {busy ? "Signing in…" : "Dev sign in"}
        </button>
      </form>
    </section>
  );
}

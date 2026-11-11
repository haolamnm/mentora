"use client";

import { useState } from "react";
import { useGo } from "@/lib/useGo";
import { Book, Building, Teacher, TickCircle } from "reicon-react";

type Role = "mentee" | "mentor";
type Level = "high_school" | "university";

const ROLES: { value: Role; title: string; body: string; Icon: typeof Book }[] = [
  {
    value: "mentee",
    title: "Mentee",
    body: "I want help with my courses and to study with a peer mentor.",
    Icon: Book,
  },
  {
    value: "mentor",
    title: "Mentor",
    body: "I want to tutor other students in subjects I'm strong at.",
    Icon: Teacher,
  },
];

const LEVELS: { value: Level; title: string; hint: string }[] = [
  { value: "high_school", title: "High school", hint: "THPT · grades 10–12" },
  { value: "university", title: "University", hint: "ĐH · undergraduate" },
];

export default function OnboardingForm({
  defaultName,
  next,
}: {
  defaultName: string;
  next: string | null;
}) {
  const [role, setRole] = useState<Role | null>(null);
  const [level, setLevel] = useState<Level | null>(null);
  const [displayName, setDisplayName] = useState(defaultName);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const go = useGo();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!role || !level) {
      setError("Choose a role and your school level to continue.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const res = await fetch("/api/auth/onboarding", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          role,
          school_level: level,
          display_name: displayName.trim() || undefined,
          next,
        }),
      });
      const body = await res.json().catch(() => ({}));
      if (res.ok) return go(body.redirect_to);
      if (res.status === 401) return go("/login?next=%2Fonboarding");
      if (body.code === "account_suspended") return go("/suspended");
      if (res.status === 409) return go("/");
      setError(body.message ?? "Something went wrong, please try again.");
    } catch {
      setError("Something went wrong, please try again.");
    }
    setBusy(false);
  }

  return (
    <form onSubmit={submit} className="mt-6 grid gap-6">
      <fieldset>
        <legend className="text-xs font-black uppercase tracking-wider text-slate-500">
          How will you use Mentora?
        </legend>
        <div className="mt-2 grid sm:grid-cols-2 gap-3">
          {ROLES.map(({ value, title, body, Icon }) => {
            const active = role === value;
            return (
              <label
                key={value}
                className={`relative cursor-pointer rounded-xl border p-4 transition-all ${
                  active
                    ? "border-slate-900 bg-slate-900 text-white shadow-2xs"
                    : "border-slate-200 bg-white hover:border-slate-400"
                }`}
              >
                <input
                  type="radio"
                  name="role"
                  value={value}
                  checked={active}
                  onChange={() => setRole(value)}
                  className="sr-only"
                />
                <div className="flex items-center gap-2">
                  <Icon size={20} className={active ? "text-amber-400" : "text-slate-700"} />
                  <span className="font-extrabold">{title}</span>
                  {active && <TickCircle size={18} className="ml-auto text-amber-400" />}
                </div>
                <p className={`mt-1.5 text-xs ${active ? "text-slate-300" : "text-slate-500"}`}>
                  {body}
                </p>
              </label>
            );
          })}
        </div>
      </fieldset>

      <fieldset>
        <legend className="text-xs font-black uppercase tracking-wider text-slate-500">
          School level
        </legend>
        <div className="mt-2 grid grid-cols-2 gap-3">
          {LEVELS.map(({ value, title, hint }) => {
            const active = level === value;
            return (
              <label
                key={value}
                className={`cursor-pointer rounded-xl border px-4 py-3 transition-all ${
                  active
                    ? "border-amber-500 bg-amber-50 ring-2 ring-amber-300"
                    : "border-slate-200 bg-white hover:border-slate-400"
                }`}
              >
                <input
                  type="radio"
                  name="school_level"
                  value={value}
                  checked={active}
                  onChange={() => setLevel(value)}
                  className="sr-only"
                />
                <div className="flex items-center gap-2 font-bold text-sm">
                  <Building size={16} className="text-slate-600" />
                  {title}
                </div>
                <p className="text-xs text-slate-500">{hint}</p>
              </label>
            );
          })}
        </div>
      </fieldset>

      <label className="grid gap-1 text-xs font-black uppercase tracking-wider text-slate-500">
        Display name
        <input
          type="text"
          maxLength={80}
          value={displayName}
          onChange={(e) => setDisplayName(e.target.value)}
          className="px-3 py-2 text-sm font-normal normal-case tracking-normal text-slate-900 bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-amber-400"
        />
      </label>

      {error && (
        <p role="alert" className="text-sm font-semibold text-red-700">
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={busy}
        className="py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 disabled:opacity-60 text-white text-sm font-bold"
      >
        {busy ? "Saving…" : "Continue"}
      </button>
    </form>
  );
}

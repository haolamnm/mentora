"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { Teacher, Book, TickCircle, ArrowRight } from "reicon-react";
import { btn } from "@/components/ui/Proto";

const ROLES = [
  {
    id: "student",
    title: "I want to learn",
    sub: "Student / Mentee",
    body: "Find a verified peer mentor, book a private session, get flashcards afterwards.",
    icon: Book,
  },
  {
    id: "mentor",
    title: "I want to mentor",
    sub: "Peer Mentor",
    body: "Share courses you aced, set your scope and availability, build a reputation.",
    icon: Teacher,
  },
] as const;

const LEVELS = [
  { id: "thpt", label: "THPT (cấp 3)", hint: "Grades 10–12" },
  { id: "dh", label: "Đại học", hint: "University undergraduate" },
] as const;

export default function OnboardingPage() {
  const [role, setRole] = useState<string>("student");
  const [level, setLevel] = useState<string>("thpt");
  const [grade, setGrade] = useState("12");
  const [subjects, setSubjects] = useState<string[]>(["Toán 12", "Vật lý 12"]);
  const allSubjects = ["Toán 12", "Vật lý 12", "Hóa học 12", "Ngữ văn 12", "Tiếng Anh · IELTS", "SAT Math"];

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <header className="h-16 px-6 flex items-center justify-between border-b border-slate-200 bg-white">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg overflow-hidden border border-amber-400 bg-amber-50">
            <Image src="/meowtor-avatar.svg" alt="" width={32} height={32} />
          </div>
          <span className="font-black text-lg tracking-tight text-slate-900">Mentora</span>
        </div>
        <div className="flex items-center gap-2 text-xs text-slate-600">
          <div className="w-7 h-7 rounded-full bg-sky-600 text-white flex items-center justify-center text-[11px] font-black">MT</div>
          minhtran2009@gmail.com
        </div>
      </header>

      <main className="flex-1 flex items-start justify-center px-4 py-10">
        <div className="w-full max-w-2xl">
          {/* Progress */}
          <ol className="flex items-center gap-2 text-[11px] font-bold mb-6" aria-label="Onboarding progress">
            <li className="flex items-center gap-1.5 text-emerald-700"><TickCircle size={14} weight="Filled" /> Google account linked</li>
            <li className="h-px flex-1 bg-slate-300" aria-hidden />
            <li className="flex items-center gap-1.5 text-slate-900"><span className="w-5 h-5 rounded-full bg-slate-900 text-white flex items-center justify-center text-[10px]">2</span> Role &amp; level</li>
            <li className="h-px flex-1 bg-slate-300" aria-hidden />
            <li className="flex items-center gap-1.5 text-slate-400"><span className="w-5 h-5 rounded-full border border-slate-300 flex items-center justify-center text-[10px]">3</span> Dashboard</li>
          </ol>

          <div className="rounded-2xl bg-white border border-slate-200 shadow-sm p-6 sm:p-8">
            <div className="flex items-start gap-4">
              <div className="w-14 h-14 rounded-xl bg-[#FFFDF5] border border-amber-300 overflow-hidden flex-shrink-0">
                <Image src="/meowtor.svg" alt="" width={56} height={56} />
              </div>
              <div>
                <h1 className="text-2xl font-black tracking-tight text-slate-900">Welcome to Mentora, Minh!</h1>
                <p className="text-sm text-slate-600 mt-1">
                  First time here, so two quick questions. You can switch roles later from the top bar.
                </p>
              </div>
            </div>

            <fieldset className="mt-8">
              <legend className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">1 · How will you use Mentora?</legend>
              <div className="grid sm:grid-cols-2 gap-3">
                {ROLES.map((r) => {
                  const Icon = r.icon;
                  const active = role === r.id;
                  return (
                    <button
                      key={r.id}
                      type="button"
                      aria-pressed={active}
                      onClick={() => setRole(r.id)}
                      className={`text-left rounded-xl border-2 p-4 transition-colors cursor-pointer ${
                        active ? "border-slate-900 bg-slate-50" : "border-slate-200 hover:border-slate-300"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className={`w-9 h-9 rounded-lg flex items-center justify-center ${active ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-600"}`}>
                          <Icon size={18} />
                        </span>
                        {active && <TickCircle size={18} weight="Filled" className="text-slate-900" />}
                      </div>
                      <div className="mt-3 text-sm font-extrabold text-slate-900">{r.title}</div>
                      <div className="text-[11px] font-bold text-amber-700">{r.sub}</div>
                      <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{r.body}</p>
                    </button>
                  );
                })}
              </div>
            </fieldset>

            <fieldset className="mt-8">
              <legend className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">2 · Your school level</legend>
              <div className="flex flex-wrap gap-2">
                {LEVELS.map((l) => (
                  <button
                    key={l.id}
                    type="button"
                    aria-pressed={level === l.id}
                    onClick={() => setLevel(l.id)}
                    className={`px-4 py-2.5 rounded-xl border text-left cursor-pointer ${
                      level === l.id ? "bg-slate-900 border-slate-900 text-white" : "bg-white border-slate-300 text-slate-800 hover:bg-slate-50"
                    }`}
                  >
                    <div className="text-sm font-bold">{l.label}</div>
                    <div className={`text-[11px] ${level === l.id ? "text-slate-300" : "text-slate-500"}`}>{l.hint}</div>
                  </button>
                ))}
                <label className="flex flex-col justify-center px-4 py-1.5 rounded-xl border border-slate-300 bg-white">
                  <span className="text-[11px] text-slate-500">Grade</span>
                  <select
                    value={grade}
                    onChange={(e) => setGrade(e.target.value)}
                    className="text-sm font-bold text-slate-900 bg-transparent focus:outline-none"
                  >
                    <option value="10">Lớp 10</option>
                    <option value="11">Lớp 11</option>
                    <option value="12">Lớp 12</option>
                  </select>
                </label>
              </div>
            </fieldset>

            <fieldset className="mt-8">
              <legend className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
                3 · Subjects you need help with <span className="normal-case font-medium text-slate-400">(optional)</span>
              </legend>
              <div className="flex flex-wrap gap-2">
                {allSubjects.map((s) => {
                  const on = subjects.includes(s);
                  return (
                    <button
                      key={s}
                      type="button"
                      aria-pressed={on}
                      onClick={() => setSubjects(on ? subjects.filter((x) => x !== s) : [...subjects, s])}
                      className={`px-3 py-1.5 rounded-full text-xs font-bold border cursor-pointer ${
                        on ? "bg-amber-100 border-amber-400 text-amber-950" : "bg-white border-slate-300 text-slate-700 hover:bg-slate-50"
                      }`}
                    >
                      {on ? "✓ " : "+ "}
                      {s}
                    </button>
                  );
                })}
              </div>
            </fieldset>

            <div className="mt-10 pt-5 border-t border-slate-100 flex items-center justify-between gap-3">
              <p className="text-xs text-slate-500">Step 2 of 2 · takes ~20 seconds</p>
              <Link href={role === "mentor" ? "/mentor/profile/edit" : "/discover"} className={btn.primary}>
                Continue to my dashboard <ArrowRight size={14} />
              </Link>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

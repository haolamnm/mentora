"use client";

import type { ReactNode } from "react";
import Link from "next/link";
import {
  Teacher,
  DocumentUpload,
  TickCircle,
  Danger,
  Calendar,
  Target,
  Clock,
  Verify,
  DocumentText,
  CloseCircle,
  Send,
  Eye,
} from "reicon-react";
import { Banner, Card, CardTitle, PageHeader, StateSwitcher, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

const STATES = ["main", "missing", "submitted"] as const;

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const BLOCKS = ["08:00", "14:00", "19:00", "20:30"];
const OPEN = new Set(["Mon-19:00", "Wed-14:00", "Wed-19:00", "Thu-19:00", "Sat-14:00", "Sat-20:30", "Sun-19:00"]);

function Field({ label, children, error, required }: { label: string; children: ReactNode; error?: string; required?: boolean }) {
  return (
    <label className="block">
      <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">
        {label} {required && <span className="text-rose-600">*</span>}
      </span>
      {children}
      {error && (
        <span className="mt-1 flex items-center gap-1 text-[11px] font-bold text-rose-700">
          <Danger size={12} weight="Filled" /> {error}
        </span>
      )}
    </label>
  );
}

const input = "w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-xs font-semibold text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900";
const inputError = "w-full px-3 py-2 rounded-lg bg-rose-50 border-2 border-rose-400 text-xs font-semibold text-slate-900 focus:outline-none";

export default function MentorProfileEditPage() {
  const state = useUiState(STATES, "main");
  const missing = state === "missing";
  const submitted = state === "submitted";

  const courses = missing ? [] : ["CS162 · Data Structures", "MTH251 · Discrete Math", "CS201 · OOP"];

  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        <PageHeader
          eyebrow="Mentor · UC-06"
          title="Publish your mentor profile"
          subtitle="Show what you've mastered, what you will and won't help with, and when you're free. An admin verifies credentials before your badge appears."
          right={
            submitted ? (
              <span className="px-3 py-1.5 rounded-full bg-amber-100 border border-amber-300 text-amber-950 text-xs font-bold flex items-center gap-1.5">
                <Clock size={14} /> Published · Pending verification
              </span>
            ) : (
              <span className="px-3 py-1.5 rounded-full bg-slate-100 border border-slate-300 text-slate-700 text-xs font-bold">Draft · autosaved 14:02</span>
            )
          }
        />

        {missing && (
          <Banner
            role="alert"
            tone="danger"
            className="mb-6"
            icon={<Danger size={16} weight="Filled" />}
            title="2 required items are missing, so we can't submit yet"
          >
            <a href="#credentials" className="underline font-bold">Upload at least one credential</a> and{" "}
            <a href="#scope" className="underline font-bold">add a course you can teach</a>. Everything else is saved.
          </Banner>
        )}
        {submitted && (
          <Banner
            tone="success"
            className="mb-6"
            icon={<TickCircle size={16} weight="Filled" />}
            title="Profile published and sent for verification"
            action={<Link href="/profile?state=unverified" className={btn.secondary}><Eye size={14} /> Preview as a student</Link>}
          >
            Students can already find and book you. Your profile shows &ldquo;Pending verification&rdquo; until an admin checks
            your 2 credentials, usually within 24 hours.
          </Banner>
        )}

        <div className="grid lg:grid-cols-[1fr_300px] gap-6">
          <div className="space-y-6">
            <Card>
              <CardTitle icon={<Teacher size={16} />}>1 · Academic background</CardTitle>
              <div className="grid sm:grid-cols-2 gap-4">
                <Field label="University / school" required>
                  <input className={input} defaultValue="VNU-HCM University of Science" />
                </Field>
                <Field label="Major & year" required>
                  <input className={input} defaultValue="Computer Science · Year 3" />
                </Field>
                <Field label="GPA">
                  <input className={input} defaultValue="3.82 / 4.0" />
                </Field>
                <Field label="Best course grades">
                  <input className={input} defaultValue="CS162 9.8 · MTH251 9.0 · CS201 9.3" />
                </Field>
              </div>
            </Card>

            <Card>
              <div id="credentials" />
              <CardTitle icon={<DocumentUpload size={16} />} right={<span className="text-[10px] font-bold text-slate-500">PDF/JPG · ≤ 10 MB · stored privately</span>}>
                2 · Credentials
              </CardTitle>
              {missing ? (
                <div className="rounded-xl border-2 border-dashed border-rose-400 bg-rose-50 p-6 text-center">
                  <DocumentUpload size={26} className="mx-auto text-rose-500" />
                  <div className="mt-2 text-sm font-bold text-slate-900">Drop your transcript or certificate here</div>
                  <div className="text-xs text-slate-600">or <span className="underline font-bold">browse files</span></div>
                  <div className="mt-3 inline-flex items-center gap-1 text-[11px] font-bold text-rose-700">
                    <Danger size={12} weight="Filled" /> Required: at least one official transcript or certificate
                  </div>
                </div>
              ) : (
                <ul className="space-y-2">
                  {[
                    { n: "HCMUS_transcript_2025-2026.pdf", s: "1.8 MB", t: "Official transcript" },
                    { n: "CS162_grade_report.jpg", s: "640 KB", t: "Course grade proof" },
                  ].map((f) => (
                    <li key={f.n} className="flex items-center gap-3 p-3 rounded-xl border border-slate-200 bg-slate-50">
                      <span className="w-9 h-9 rounded-lg bg-white border border-slate-200 flex items-center justify-center text-slate-600"><DocumentText size={18} /></span>
                      <div className="flex-1 min-w-0">
                        <div className="text-xs font-bold text-slate-900 truncate">{f.n}</div>
                        <div className="text-[11px] text-slate-500">{f.t} · {f.s}</div>
                      </div>
                      <span className="text-[11px] font-bold text-emerald-700 flex items-center gap-1"><TickCircle size={13} weight="Filled" /> Uploaded</span>
                      <button aria-label={`Remove ${f.n}`} className="text-slate-400 hover:text-slate-700"><CloseCircle size={16} /></button>
                    </li>
                  ))}
                </ul>
              )}
            </Card>

            <Card>
              <div id="scope" />
              <CardTitle icon={<Target size={16} />}>3 · Mentee scope</CardTitle>
              <div className="grid sm:grid-cols-2 gap-4">
                <Field label="Courses I can teach" required error={missing ? "Add at least one course you can teach" : undefined}>
                  <div className={`${missing ? inputError : input} flex flex-wrap gap-1.5 min-h-[40px] items-center`}>
                    {courses.map((c) => (
                      <span key={c} className="px-2 py-0.5 rounded-md bg-slate-900 text-white text-[11px] font-bold">{c} ✕</span>
                    ))}
                    <span className="text-slate-400 font-medium">{missing ? "Type a course code, e.g. CS162" : "+ add"}</span>
                  </div>
                </Field>
                <Field label="Session types">
                  <div className="flex flex-wrap gap-1.5">
                    {["Exam prep", "Homework guidance", "Freshman orientation", "Project review"].map((t, i) => (
                      <span key={t} className={`px-2.5 py-1 rounded-full text-[11px] font-bold border ${i < 3 ? "bg-amber-100 border-amber-300 text-amber-950" : "bg-white border-slate-300 text-slate-600"}`}>
                        {i < 3 ? "✓ " : "+ "}
                        {t}
                      </span>
                    ))}
                  </div>
                </Field>
                <Field label="Out of scope (shown to students)">
                  <textarea rows={2} className={input} defaultValue="Writing graded assignments for you; courses I haven't completed (CS300+)." />
                </Field>
                <Field label="Teaching style">
                  <textarea rows={2} className={input} defaultValue="Whiteboard-first; I ask you to explain before I do." />
                </Field>
              </div>
            </Card>

            <Card>
              <CardTitle icon={<Calendar size={16} />} right={<span className="text-[10px] font-bold text-slate-500">Recurring weekly · GMT+7 · 7 slots</span>}>
                4 · Weekly availability
              </CardTitle>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-center">
                  <thead>
                    <tr className="text-slate-500">
                      <th className="py-1.5 text-left font-bold">Start</th>
                      {DAYS.map((d) => <th key={d} className="py-1.5 font-bold">{d}</th>)}
                    </tr>
                  </thead>
                  <tbody>
                    {BLOCKS.map((b) => (
                      <tr key={b}>
                        <td className="py-1 text-left font-mono text-[11px] text-slate-600">{b}</td>
                        {DAYS.map((d) => {
                          const on = OPEN.has(`${d}-${b}`);
                          return (
                            <td key={d} className="p-1">
                              <span className={`block h-7 rounded-md border ${on ? "bg-emerald-500 border-emerald-600" : "bg-slate-50 border-slate-200"}`} aria-label={`${d} ${b} ${on ? "open" : "closed"}`} />
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </div>

          {/* Sidebar */}
          <aside className="space-y-4 lg:sticky lg:top-20 self-start">
            <Card>
              <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-3">Checklist</div>
              <ul className="space-y-2 text-xs font-semibold">
                {[
                  ["Academic background", true],
                  ["Credentials", !missing],
                  ["Mentee scope", !missing],
                  ["Weekly availability", true],
                ].map(([l, ok]) => (
                  <li key={l as string} className={`flex items-center gap-2 ${ok ? "text-slate-800" : "text-rose-700"}`}>
                    {ok ? <TickCircle size={15} weight="Filled" className="text-emerald-600" /> : <Danger size={15} weight="Filled" />}
                    {l}
                  </li>
                ))}
              </ul>
              <div className="mt-5">
                {submitted ? (
                  <ol className="space-y-2 text-xs">
                    <li className="flex items-center gap-2 text-emerald-700 font-bold"><TickCircle size={15} weight="Filled" /> Submitted · 14:05</li>
                    <li className="flex items-center gap-2 text-amber-800 font-bold"><Clock size={15} /> Admin review · ≤ 24 h</li>
                    <li className="flex items-center gap-2 text-slate-400 font-bold"><Verify size={15} /> Verified badge</li>
                  </ol>
                ) : (
                  missing ? (
                    <span aria-disabled="true" className={`${btn.disabled} w-full py-2.5`}>
                      <Send size={14} /> Submit for verification
                    </span>
                  ) : (
                    <Link href="/mentor/profile/edit?state=submitted" className={`${btn.primary} w-full py-2.5`}>
                      <Send size={14} /> Submit for verification
                    </Link>
                  )
                )}
                {missing && <p className="mt-2 text-[11px] text-rose-700 font-semibold text-center">Fix 2 items to submit</p>}
              </div>
            </Card>
            <div className="rounded-2xl bg-slate-900 text-white p-4 text-xs leading-relaxed">
              <div className="font-bold mb-1 flex items-center gap-1.5"><Verify size={14} weight="Filled" className="text-emerald-400" /> Why verification?</div>
              Students only see a verified badge after an admin has checked your documents. Unverified profiles stay
              browsable but are clearly flagged.
            </div>
          </aside>
        </div>
      </div>
      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main 1–3 · Edit profile" },
          { id: "missing", label: "Alt 1a · Missing fields" },
          { id: "submitted", label: "Main 4 · Submitted (Pending)" },
        ]}
      />
    </div>
  );
}

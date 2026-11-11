"use client";

import Link from "next/link";
import {
  Flag,
  Warning,
  EyeSlash,
  UserRemove,
  TickCircle,
  Book,
  Edit,
  Archive,
  Add,
  Danger,
  Clock,
} from "reicon-react";
import { EmptyState, StateSwitcher, Toast, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/**
 * UC-11 Moderate Content & Manage Catalogue (admin)
 * main      – step 1: reports queue with context
 * actioned  – step 2: item hidden, owner notified, action logged
 * empty     – alt 1a: no reports
 * catalogue – step 3: edit course catalogue
 */
const STATES = ["main", "actioned", "empty", "catalogue"] as const;

const REPORTS = [
  {
    id: "R-311",
    kind: "Resource",
    target: "\"CS162 Lab 5 full solutions.pdf\"",
    owner: "uploaded by Phuc Vo",
    reason: "Contains answers to a currently graded lab",
    reporters: 4,
    age: "35 min",
    severity: "high",
    excerpt: "Page 2: complete C++ source for Lab 5 · Task 3 (due Fri 30 Oct) with marker comments removed.",
  },
  {
    id: "R-309",
    kind: "Review",
    target: "Review on Gia Han's profile",
    owner: "written by anonymous student",
    reason: "Harassment / personal attack",
    reporters: 2,
    age: "3 h",
    severity: "medium",
    excerpt: "\"…she clearly only got verified because…\" (comment truncated)",
  },
  {
    id: "R-305",
    kind: "Profile",
    target: "Mentor profile · Long Pham",
    owner: "mentor since Sep 2026",
    reason: "Advertising paid essay-writing service",
    reporters: 1,
    age: "1 d",
    severity: "medium",
    excerpt: "Bio: \"DM me on Zalo for done-for-you assignments, fast turnaround\"",
  },
];

const COURSES = [
  { code: "CS162", name: "Data Structures & Algorithms", dept: "Information Technology", mentors: 18, status: "active" },
  { code: "MTH251", name: "Discrete Mathematics", dept: "Mathematics & CS", mentors: 11, status: "active" },
  { code: "CS201", name: "Object-Oriented Programming", dept: "Information Technology", mentors: 9, status: "active" },
  { code: "CS163", name: "Data Structures (old code)", dept: "Information Technology", mentors: 0, status: "retired" },
  { code: "CHEM101", name: "General Chemistry", dept: "Chemistry", mentors: 6, status: "active" },
];

const sev: Record<string, string> = {
  high: "bg-rose-100 text-rose-800 border-rose-300",
  medium: "bg-amber-100 text-amber-900 border-amber-300",
};

function Tabs({ current }: { current: "reports" | "catalogue" }) {
  const base = "px-4 py-2 rounded-lg text-xs font-bold flex items-center gap-1.5";
  return (
    <div className="inline-flex p-1 rounded-xl bg-white border border-slate-200 gap-1">
      <Link href="/admin/moderation" className={`${base} ${current === "reports" ? "bg-slate-900 text-white" : "text-slate-600"}`}>
        <Flag size={14} /> Reports queue
      </Link>
      <Link href="/admin/moderation?state=catalogue" className={`${base} ${current === "catalogue" ? "bg-slate-900 text-white" : "text-slate-600"}`}>
        <Book size={14} /> Course catalogue
      </Link>
    </div>
  );
}

function ReportsQueue({ actioned }: { actioned: boolean }) {
  const [first, ...rest] = REPORTS;
  return (
    <div className="grid lg:grid-cols-[1fr_340px] gap-4">
      <div className="space-y-3">
        {/* Focused report */}
        <article className={`rounded-2xl bg-white border-2 p-5 ${actioned ? "border-slate-200 opacity-80" : "border-slate-900"}`}>
          <div className="flex flex-wrap items-center gap-2">
            <span className={`px-2 py-0.5 rounded-md border text-[10px] font-black uppercase ${sev[first.severity]}`}>{first.severity}</span>
            <span className="text-[11px] font-bold text-slate-500">{first.id} · {first.kind}</span>
            <span className="ml-auto text-[11px] text-slate-500 flex items-center gap-1"><Clock size={12} /> {first.age} ago · {first.reporters} reporters</span>
          </div>
          <h2 className="mt-2 text-base font-black text-slate-900">{first.target}</h2>
          <div className="text-[11px] text-slate-500">{first.owner}</div>
          <div className="mt-3 text-xs font-bold text-rose-800 flex items-center gap-1.5"><Danger size={14} weight="Filled" /> {first.reason}</div>
          <blockquote className="mt-2 rounded-lg bg-slate-50 border border-slate-200 p-3 text-xs text-slate-700">{first.excerpt}</blockquote>
          {actioned ? (
            <div className="mt-4 flex items-center gap-2 text-xs font-bold text-slate-700">
              <span className="px-2.5 py-1 rounded-full bg-slate-200 text-slate-800 flex items-center gap-1"><EyeSlash size={13} /> Hidden from library</span>
              <span className="text-slate-500 font-semibold">by Duc Nguyen · just now · owner notified</span>
            </div>
          ) : (
            <div className="mt-4 grid sm:grid-cols-3 gap-2">
              <button className={btn.secondary}><Warning size={14} /> Warn owner</button>
              <Link href="/admin/moderation?state=actioned" className={btn.primary}><EyeSlash size={14} /> Hide item</Link>
              <button className={btn.danger}><UserRemove size={14} /> Suspend account</button>
            </div>
          )}
        </article>

        {rest.map((r) => (
          <article key={r.id} className="rounded-2xl bg-white border border-slate-200 p-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className={`px-2 py-0.5 rounded-md border text-[10px] font-black uppercase ${sev[r.severity]}`}>{r.severity}</span>
              <span className="text-[11px] font-bold text-slate-500">{r.id} · {r.kind}</span>
              <span className="ml-auto text-[11px] text-slate-500">{r.age} ago · {r.reporters} reporter{r.reporters > 1 ? "s" : ""}</span>
            </div>
            <div className="mt-1.5 text-sm font-bold text-slate-900">{r.target}</div>
            <div className="text-[11px] text-slate-600">{r.reason}</div>
          </article>
        ))}
      </div>

      <aside className="space-y-4">
        <div className="rounded-2xl bg-white border border-slate-200 p-4">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-2">Action log</div>
          <ul className="space-y-2 text-[11px]">
            {actioned && (
              <li className="flex gap-2 p-2 rounded-lg bg-emerald-50 border border-emerald-200">
                <TickCircle size={14} weight="Filled" className="text-emerald-600 flex-shrink-0" />
                <span><b>Hid</b> R-311 &ldquo;CS162 Lab 5 full solutions.pdf&rdquo; · Phuc Vo notified · 14:32</span>
              </li>
            )}
            <li className="flex gap-2 p-2"><Warning size={14} className="text-amber-600 flex-shrink-0" /><span><b>Warned</b> Khoa Do for off-platform payment ask · 11:05</span></li>
            <li className="flex gap-2 p-2"><EyeSlash size={14} className="text-slate-500 flex-shrink-0" /><span><b>Hid</b> review R-298 · yesterday</span></li>
            <li className="flex gap-2 p-2"><UserRemove size={14} className="text-rose-600 flex-shrink-0" /><span><b>Suspended</b> spam account sv_promo88 · Oct 27</span></li>
          </ul>
        </div>
        <div className="rounded-2xl bg-slate-900 text-white p-4 text-[11px] leading-relaxed">
          Every action is logged and the owner is told what happened and why. Suspension blocks sign-in with
          &ldquo;Account under review&rdquo; (UC-01 alt 4a).
        </div>
      </aside>
    </div>
  );
}

function Catalogue() {
  return (
    <div className="grid lg:grid-cols-[1fr_340px] gap-4">
      <div className="rounded-2xl bg-white border border-slate-200 overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">412 courses · 9 departments</span>
          <button className={btn.primary}><Add size={14} /> Add course</button>
        </div>
        <table className="w-full text-xs">
          <thead className="bg-slate-50 text-[10px] uppercase tracking-wider text-slate-500">
            <tr>
              <th className="text-left px-4 py-2 font-bold">Code</th>
              <th className="text-left px-2 py-2 font-bold">Name</th>
              <th className="text-left px-2 py-2 font-bold hidden md:table-cell">Department</th>
              <th className="px-2 py-2 font-bold">Mentors</th>
              <th className="px-4 py-2" />
            </tr>
          </thead>
          <tbody>
            {COURSES.map((c) => {
              const editing = c.code === "CS201";
              const retired = c.status === "retired";
              return (
                <tr key={c.code} className={`border-t border-slate-100 ${editing ? "bg-indigo-50" : ""} ${retired ? "text-slate-400" : "text-slate-800"}`}>
                  <td className="px-4 py-2.5 font-mono font-bold">{c.code}</td>
                  <td className="px-2 py-2.5">
                    {editing ? (
                      <input aria-label="Course name" defaultValue="Object-Oriented Programming (C++)" className="w-full px-2 py-1 rounded-md border-2 border-indigo-500 bg-white text-xs font-semibold" />
                    ) : (
                      <span className={retired ? "line-through" : "font-semibold"}>{c.name}</span>
                    )}
                  </td>
                  <td className="px-2 py-2.5 hidden md:table-cell">{c.dept}</td>
                  <td className="px-2 py-2.5 text-center">{c.mentors}</td>
                  <td className="px-4 py-2.5 text-right">
                    {retired ? (
                      <span className="px-2 py-0.5 rounded-md bg-slate-100 text-[10px] font-bold">Retired → CS162</span>
                    ) : editing ? (
                      <span className="text-[11px] font-bold text-indigo-700">Editing</span>
                    ) : (
                      <span className="inline-flex gap-2 text-slate-400"><Edit size={14} /><Archive size={14} /></span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <aside className="rounded-2xl bg-white border border-slate-200 p-4 self-start">
        <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-3">Edit CS201</div>
        <div className="space-y-3 text-xs">
          <label className="block">
            <span className="block text-[10px] font-bold uppercase text-slate-500 mb-1">Code</span>
            <input defaultValue="CS201" className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 font-mono font-bold" />
          </label>
          <label className="block">
            <span className="block text-[10px] font-bold uppercase text-slate-500 mb-1">Name</span>
            <input defaultValue="Object-Oriented Programming (C++)" className="w-full px-3 py-2 rounded-lg bg-white border-2 border-indigo-500 font-semibold" />
          </label>
          <label className="block">
            <span className="block text-[10px] font-bold uppercase text-slate-500 mb-1">Department</span>
            <select defaultValue="it" className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 font-semibold">
              <option value="it">Information Technology</option>
              <option value="math">Mathematics &amp; CS</option>
            </select>
          </label>
          <div className="rounded-lg bg-amber-50 border border-amber-300 p-2.5 text-[11px] text-amber-950">
            Saving refreshes the Discover facets and the 9 mentor profiles linked to CS201.
          </div>
          <div className="flex gap-2 justify-end">
            <button className={btn.secondary}>Cancel</button>
            <button className={btn.primary}>Save changes</button>
          </div>
        </div>
      </aside>
    </div>
  );
}

export default function AdminModerationPage() {
  const state = useUiState(STATES, "main");
  const catalogue = state === "catalogue";

  return (
    <div className="min-h-screen bg-slate-100 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex flex-wrap items-end justify-between gap-4 mb-5">
          <div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-indigo-700">Admin · UC-11</div>
            <h1 className="text-2xl font-black tracking-tight text-slate-900">{catalogue ? "Course catalogue" : "Moderation"}</h1>
            <p className="text-sm text-slate-600">
              {catalogue ? "Course codes power search facets and mentor course links." : "Reported profiles, reviews and resources, highest severity first."}
            </p>
          </div>
          <Tabs current={catalogue ? "catalogue" : "reports"} />
        </div>

        {catalogue ? (
          <Catalogue />
        ) : state === "empty" ? (
          <EmptyState
            icon={<TickCircle size={26} weight="Filled" />}
            title="No open reports"
            body="The queue is clear. New reports from students and mentors will appear here, highest severity first."
            actions={<Link href="/admin/moderation?state=catalogue" className={btn.secondary}><Book size={14} /> Review course catalogue</Link>}
          />
        ) : (
          <ReportsQueue actioned={state === "actioned"} />
        )}
      </div>

      {state === "actioned" && (
        <Toast tone="success" icon={<EyeSlash size={16} />} title="Item hidden · action logged" body="Phuc Vo was notified with the reason. 2 reports left in the queue." />
      )}

      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main 1 · Reports queue" },
          { id: "actioned", label: "Main 2 · Item hidden" },
          { id: "empty", label: "Alt 1a · No reports" },
          { id: "catalogue", label: "Main 3 · Edit catalogue" },
        ]}
      />
    </div>
  );
}

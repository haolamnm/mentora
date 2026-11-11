"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { Clock, Book, Flash, Calendar, Star, Users, TrendUp, Lock, ArrowRight, Cards, MessageText } from "reicon-react";
import { Card, CardTitle, EmptyState, PageHeader, btn } from "@/components/ui/Proto";

/**
 * UC-09 Track Study Progress Analytics
 * main   – student view (/dashboard) (hours, mastered topics, upcoming sessions, confidence trend)
 * mentor – mentor view (/mentor/analytics) (teaching hours, retention, feedback trend)
 * empty  – alt 1a: no history yet (/dashboard?state=empty)
 */
export type DashboardVariant = "main" | "mentor" | "empty";

function Kpi({ icon, label, value, delta }: { icon: ReactNode; label: string; value: string; delta?: string }) {
  return (
    <div className="rounded-2xl bg-white border border-slate-200 p-4">
      <div className="flex items-center gap-2 text-[11px] font-bold uppercase tracking-wider text-slate-500">
        <span className="text-slate-400">{icon}</span>
        {label}
      </div>
      <div className="mt-2 text-2xl font-black text-slate-900 tracking-tight">{value}</div>
      {delta && <div className="text-[11px] font-bold text-emerald-700 mt-0.5 flex items-center gap-1"><TrendUp size={12} /> {delta}</div>}
    </div>
  );
}

function BarChart({ values, labels, unit, color = "#4f46e5" }: { values: number[]; labels: string[]; unit: string; color?: string }) {
  const max = Math.max(...values) * 1.15;
  const W = 520;
  const H = 180;
  const bw = W / values.length;
  return (
    <svg viewBox={`0 0 ${W} ${H + 24}`} className="w-full h-auto" role="img" aria-label={`Bar chart, ${unit} per week`}>
      {[0.25, 0.5, 0.75, 1].map((g) => (
        <line key={g} x1="0" x2={W} y1={H - H * g} y2={H - H * g} stroke="#e2e8f0" strokeDasharray="3 4" />
      ))}
      {values.map((v, i) => {
        const h = (v / max) * H;
        const last = i === values.length - 1;
        return (
          <g key={i}>
            <rect x={i * bw + bw * 0.22} y={H - h} width={bw * 0.56} height={h} rx="4" fill={color} opacity={last ? 1 : 0.55} />
            <text x={i * bw + bw / 2} y={H - h - 6} textAnchor="middle" fontSize="11" fontWeight="700" fill="#334155">{v}</text>
            <text x={i * bw + bw / 2} y={H + 16} textAnchor="middle" fontSize="11" fill="#64748b">{labels[i]}</text>
          </g>
        );
      })}
    </svg>
  );
}

function LineChart({ series, labels, max, ticks }: { series: { name: string; color: string; values: number[] }[]; labels: string[]; max: number; ticks: string[] }) {
  const W = 520;
  const H = 170;
  const step = W / (labels.length - 1);
  return (
    <div>
      <svg viewBox={`-30 0 ${W + 40} ${H + 24}`} className="w-full h-auto" role="img" aria-label="Trend line chart">
        {ticks.map((t, i) => {
          const y = H - (H * i) / (ticks.length - 1);
          return (
            <g key={t}>
              <line x1="0" x2={W} y1={y} y2={y} stroke="#e2e8f0" strokeDasharray="3 4" />
              <text x="-8" y={y + 4} textAnchor="end" fontSize="10" fill="#64748b">{t}</text>
            </g>
          );
        })}
        {series.map((s) => (
          <g key={s.name}>
            <polyline
              fill="none"
              stroke={s.color}
              strokeWidth="2.5"
              strokeLinejoin="round"
              points={s.values.map((v, i) => `${i * step},${H - (v / max) * H}`).join(" ")}
            />
            {s.values.map((v, i) => (
              <circle key={i} cx={i * step} cy={H - (v / max) * H} r="3.5" fill="white" stroke={s.color} strokeWidth="2" />
            ))}
          </g>
        ))}
        {labels.map((l, i) => (
          <text key={l} x={i * step} y={H + 18} textAnchor="middle" fontSize="11" fill="#64748b">{l}</text>
        ))}
      </svg>
      <div className="flex flex-wrap gap-4 mt-1">
        {series.map((s) => (
          <span key={s.name} className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-700">
            <span className="w-3 h-1 rounded-full" style={{ background: s.color }} /> {s.name}
          </span>
        ))}
      </div>
    </div>
  );
}

const WEEKS = ["W37", "W38", "W39", "W40", "W41", "W42", "W43", "W44"];

function StudentView() {
  return (
    <>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <Kpi icon={<Clock size={14} />} label="Study hours" value="18.5 h" delta="+3.5 h vs last month" />
        <Kpi icon={<Calendar size={14} />} label="Sessions" value="7" delta="2 this week" />
        <Kpi icon={<Book size={14} />} label="Topics mastered" value="12" delta="+4 this month" />
        <Kpi icon={<Flash size={14} />} label="Flashcard recall" value="86%" delta="+9 pts" />
      </div>
      <div className="grid lg:grid-cols-[1.4fr_1fr] gap-6">
        <div className="space-y-6">
          <Card>
            <CardTitle icon={<Clock size={16} />} right={<span className="text-[10px] font-bold text-slate-500">Hours per week · sessions + flashcards</span>}>
              Study hours
            </CardTitle>
            <BarChart values={[1.5, 2, 1, 2.5, 3, 2, 3.5, 3]} labels={WEEKS} unit="hours" />
          </Card>
          <Card>
            <CardTitle icon={<TrendUp size={16} />} right={<span className="text-[10px] font-bold text-slate-500">Self-rated after each flashcard review</span>}>
              Confidence trend
            </CardTitle>
            <LineChart
              max={4}
              ticks={["New", "Shaky", "OK", "Solid", "Mastered"]}
              labels={WEEKS}
              series={[
                { name: "AVL trees", color: "#4f46e5", values: [0.5, 1, 1, 1.5, 2, 2.5, 3, 3.5] },
                { name: "Graph traversal", color: "#d97706", values: [1, 1, 1.5, 1.5, 2, 2, 2, 2.5] },
                { name: "Discrete math proofs", color: "#059669", values: [2, 2, 2.5, 2.5, 2.5, 3, 3, 3] },
              ]}
            />
          </Card>
        </div>
        <div className="space-y-6">
          <Card>
            <CardTitle icon={<Calendar size={16} />}>Upcoming sessions</CardTitle>
            <ul className="space-y-2">
              {[
                ["Sat 31 Oct · 14:00", "Hao Lam", "CS162 · Deletion cases"],
                ["Tue 03 Nov · 19:00", "Quynh Anh", "MTH251 · Induction"],
              ].map(([w, m, t]) => (
                <li key={w} className="flex items-center gap-3 p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <span className="w-9 h-9 rounded-lg bg-indigo-600 text-white flex items-center justify-center text-[11px] font-black">{m.split(" ").map((x) => x[0]).join("")}</span>
                  <div className="flex-1 min-w-0">
                    <div className="text-xs font-bold text-slate-900">{t}</div>
                    <div className="text-[11px] text-slate-500">{w} · with {m}</div>
                  </div>
                </li>
              ))}
            </ul>
          </Card>
          <Card>
            <CardTitle icon={<Book size={16} />}>Mastered topics</CardTitle>
            <div className="flex flex-wrap gap-1.5">
              {["Balance factor", "LL / RR rotations", "LR / RL rotations", "BFS", "Big-O basics", "Proof by induction", "Set notation", "Hashing"].map((t) => (
                <span key={t} className="px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-900 text-[11px] font-bold">✓ {t}</span>
              ))}
              <span className="px-2.5 py-1 rounded-full bg-slate-100 border border-slate-200 text-slate-600 text-[11px] font-bold">+4 more</span>
            </div>
          </Card>
          <Card>
            <CardTitle icon={<Lock size={16} />}>Past sessions</CardTitle>
            <Link href="/session/archived" className="flex items-center gap-3 p-3 rounded-xl border border-slate-200 bg-slate-50 hover:bg-slate-100">
              <span className="w-9 h-9 rounded-lg bg-slate-300 text-slate-700 flex items-center justify-center"><Lock size={16} weight="Filled" /></span>
              <div className="flex-1">
                <div className="text-xs font-bold text-slate-900">CS162 · AVL Tree Rebalancing</div>
                <div className="text-[11px] text-slate-500">Archived · Sat 24 Oct · 4 flashcards</div>
              </div>
              <ArrowRight size={14} className="text-slate-400" />
            </Link>
          </Card>
        </div>
      </div>
    </>
  );
}

function MentorView() {
  return (
    <>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <Kpi icon={<Clock size={14} />} label="Teaching hours" value="41 h" delta="+6 h this month" />
        <Kpi icon={<Star size={14} />} label="Avg rating" value="4.95" delta="43 reviews" />
        <Kpi icon={<Users size={14} />} label="Mentee retention" value="78%" delta="book a 2nd session" />
        <Kpi icon={<Cards size={14} />} label="Decks generated" value="38" delta="for 17 mentees" />
      </div>
      <div className="grid lg:grid-cols-[1.4fr_1fr] gap-6">
        <div className="space-y-6">
          <Card>
            <CardTitle icon={<Clock size={16} />} right={<span className="text-[10px] font-bold text-slate-500">Hours per week</span>}>
              Teaching hours
            </CardTitle>
            <BarChart values={[3, 4, 4, 5, 6, 5, 7, 7]} labels={WEEKS} unit="hours" color="#059669" />
          </Card>
          <Card>
            <CardTitle icon={<TrendUp size={16} />} right={<span className="text-[10px] font-bold text-slate-500">Average per week, 1–5</span>}>
              Feedback trend
            </CardTitle>
            <LineChart
              max={5}
              ticks={["0", "1", "2", "3", "4", "5"]}
              labels={WEEKS}
              series={[
                { name: "Clarity", color: "#4f46e5", values: [4.5, 4.6, 4.7, 4.7, 4.8, 4.9, 5, 4.9] },
                { name: "Patience", color: "#059669", values: [4.8, 4.8, 4.9, 4.9, 5, 5, 5, 5] },
                { name: "Punctuality", color: "#d97706", values: [4.2, 4.4, 4.3, 4.6, 4.7, 4.7, 4.8, 4.9] },
              ]}
            />
          </Card>
        </div>
        <div className="space-y-6">
          <Card>
            <CardTitle icon={<Users size={16} />}>Mentee retention</CardTitle>
            {[
              ["Returning (2+ sessions)", 78, "bg-emerald-500"],
              ["One session so far", 22, "bg-slate-300"],
            ].map(([l, v, c]) => (
              <div key={l as string} className="mb-3">
                <div className="flex justify-between text-xs font-semibold text-slate-700"><span>{l}</span><span>{v}%</span></div>
                <div className="mt-1 h-2 rounded-full bg-slate-100 overflow-hidden"><div className={`h-full ${c}`} style={{ width: `${v}%` }} /></div>
              </div>
            ))}
          </Card>
          <Card>
            <CardTitle icon={<MessageText size={16} />}>Latest feedback</CardTitle>
            <blockquote className="text-xs text-slate-700 leading-relaxed border-l-4 border-amber-400 pl-3">
              &ldquo;Explained LR vs RL rotations with a whiteboard sketch that finally made it click.&rdquo;
              <footer className="mt-1 text-[11px] text-slate-500 font-semibold">Anh Tri · ★★★★★ · Sat 24 Oct</footer>
            </blockquote>
          </Card>
        </div>
      </div>
    </>
  );
}

export default function Dashboard({ variant: state }: { variant: DashboardVariant }) {
  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        <PageHeader
          eyebrow={state === "mentor" ? "Mentor analytics · UC-09" : "My progress · UC-09"}
          title={state === "mentor" ? "Teaching analytics, Hao Lam" : state === "empty" ? "Your progress, Minh" : "Your progress, Anh Tri"}
          subtitle={state === "mentor" ? "Retention, teaching hours and how mentees rate you over time." : "Study hours, mastered topics, upcoming sessions and how your confidence is trending."}
          right={
            state !== "empty" && (
              <div className="flex rounded-lg border border-slate-300 bg-white p-0.5 text-xs font-bold">
                {["30 days", "Semester", "All time"].map((r, i) => (
                  <span key={r} className={`px-3 py-1.5 rounded-md ${i === 1 ? "bg-slate-900 text-white" : "text-slate-600"}`}>{r}</span>
                ))}
              </div>
            )
          }
        />
        {state === "empty" ? (
          <div className="space-y-6">
            <EmptyState
              withMeowtor
              title="No study history yet"
              body="Your hours, mastered topics and confidence trend show up here after your first completed session."
              actions={
                <>
                  <Link href="/discover" className={btn.primary}>Find your first mentor <ArrowRight size={14} /></Link>
                  <Link href="/" className={btn.secondary}>Browse the feed</Link>
                </>
              }
            />
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 opacity-60" aria-hidden>
              {["Study hours", "Sessions", "Topics mastered", "Flashcard recall"].map((l) => (
                <div key={l} className="rounded-2xl bg-white border border-dashed border-slate-300 p-4">
                  <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">{l}</div>
                  <div className="mt-2 text-2xl font-black text-slate-300">—</div>
                </div>
              ))}
            </div>
          </div>
        ) : state === "mentor" ? (
          <MentorView />
        ) : (
          <StudentView />
        )}
      </div>
    </div>
  );
}

"use client";

import Link from "next/link";
import {
  Danger,
  Document,
  TickCircle,
  Calendar,
  Clock,
  Link as LinkIcon,
  Notification,
  CalendarTick,
  Notes,
  Timer,
  ArrowRight,
  CalendarAdd,
} from "reicon-react";
import { Banner, MeowtorAvatar, Modal, StudyBoosterBadge, btn } from "@/components/ui/Proto";

/* UC-03 alt 3b: Study Brief missing -> Meowtor guided intake (asks, never answers) */
export function BriefIntake() {
  const turns = [
    { q: "Which course and topic is this session for?", a: "CS162 · AVL trees (midterm in 5 days)" },
    { q: "What have you already tried on your own?", a: "Re-read lecture 7 and did 2 insertion exercises, got the second one wrong." },
  ];
  return (
    <div className="rounded-2xl border border-amber-300 bg-white p-5 shadow-2xs">
      <div className="flex items-center justify-between gap-3 pb-3 mb-4 border-b border-slate-100">
        <div className="flex items-center gap-2">
          <Document size={16} className="text-amber-600" />
          <h2 className="text-sm font-extrabold text-slate-900">2. Study Brief · guided intake</h2>
        </div>
        <StudyBoosterBadge />
      </div>

      <Banner tone="warning" icon={<Clock size={16} weight="Filled" />} title="Booking paused: no study brief attached yet" className="mb-4">
        Mentors accept briefed sessions faster. Answer 3 short questions with Meowtor, or skip and confirm without one.
      </Banner>

      <ol className="space-y-3" aria-label="Study brief intake conversation">
        {turns.map((t, i) => (
          <li key={i} className="space-y-2">
            <div className="flex items-start gap-2.5">
              <MeowtorAvatar size={26} />
              <div className="rounded-xl rounded-tl-sm bg-[#FFFDF5] border border-amber-200 px-3 py-2 text-xs text-slate-800 max-w-md">{t.q}</div>
            </div>
            <div className="flex justify-end">
              <div className="rounded-xl rounded-tr-sm bg-slate-900 text-white px-3 py-2 text-xs max-w-md">{t.a}</div>
            </div>
          </li>
        ))}
        <li className="flex items-start gap-2.5">
          <MeowtorAvatar size={26} />
          <div className="rounded-xl rounded-tl-sm bg-[#FFFDF5] border-2 border-amber-400 px-3 py-2.5 text-xs text-slate-800 max-w-lg">
            <div className="font-bold text-slate-900">Question 3 of 3 · Where exactly do you get stuck?</div>
            <p className="mt-1 text-slate-600">Pick the closest one. Your mentor will start from here.</p>
            <div className="mt-2.5 flex flex-wrap gap-1.5">
              {["Choosing LR vs RL rotation", "Updating heights after rotating", "Tracing deletion cases", "Something else…"].map((c, i) => (
                <button
                  key={c}
                  className={`px-2.5 py-1 rounded-full text-[11px] font-bold border cursor-pointer ${
                    i === 0 ? "bg-amber-400 border-amber-500 text-slate-950" : "bg-white border-slate-300 text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  {c}
                </button>
              ))}
            </div>
          </div>
        </li>
      </ol>

      <div className="mt-5 pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-[11px] text-slate-500">
          <span className="w-24 h-1.5 rounded-full bg-slate-200 overflow-hidden"><span className="block h-full w-2/3 bg-amber-500" /></span>
          2 of 3 answered
        </div>
        <div className="flex gap-2">
          <button className={btn.secondary}>Skip brief</button>
          <button className={btn.gold}>Attach brief to booking</button>
        </div>
      </div>
    </div>
  );
}

/* Meowtor rate-limited (HTTP 429) -> standard template, booking unaffected */
export function BriefFallback() {
  const fields = [
    { label: "Course & topic", value: "CS162 · AVL trees" },
    { label: "What I've already tried", value: "Re-read lecture 7; 2 insertion exercises (1 wrong)." },
    { label: "Where I get stuck", value: "" },
    { label: "Goal for this session", value: "" },
  ];
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
      <div className="flex items-center justify-between gap-3 pb-3 mb-4 border-b border-slate-100">
        <div className="flex items-center gap-2">
          <Document size={16} className="text-amber-600" />
          <h2 className="text-sm font-extrabold text-slate-900">2. Study Brief</h2>
        </div>
        <span className="px-2 py-0.5 rounded-full bg-slate-100 border border-slate-300 text-slate-700 text-[10px] font-bold">
          Standard template · no AI
        </span>
      </div>

      <Banner
        tone="meowtor"
        icon={<MeowtorAvatar size={30} className="border-0" />}
        title="Meowtor is catching its breath — using a standard plan"
        action={
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white border border-amber-300 text-[11px] font-bold text-amber-900">
            <Timer size={13} /> Retry in 0:42
          </span>
        }
        className="mb-4"
      >
        Too many requests right now (HTTP 429). We switched to the standard brief template so you can keep going.
        Your slot hold and booking are not affected.
      </Banner>

      <div className="grid sm:grid-cols-2 gap-3">
        {fields.map((f) => (
          <label key={f.label} className="block">
            <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">{f.label}</span>
            <textarea
              rows={2}
              defaultValue={f.value}
              placeholder="Type a sentence or two…"
              className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-slate-900 text-xs focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900 resize-none"
            />
          </label>
        ))}
      </div>
    </div>
  );
}

/* UC-03 alt 3a: 409 Conflict -> slot was just taken */
export function ConflictModal() {
  const alternatives = [
    { label: "Sat 24 · 20:30", tag: "Same day" },
    { label: "Sun 25 · 19:00", tag: "Best match" },
    { label: "Wed 21 · 14:00", tag: "Earliest" },
  ];
  return (
    <Modal
      tone="danger"
      icon={<Danger size={20} weight="Filled" />}
      title="Slot was just taken"
      footer={
        <>
          <Link href="/booking" className={btn.secondary}>Back to calendar</Link>
          <Link href="/booking?state=confirmed" className={btn.primary}>Book Sun 25 · 19:00</Link>
        </>
      }
    >
      <p>
        Another student confirmed <strong className="text-slate-900">Sat 24 Oct · 14:00–15:00</strong> with Hao Lam a few
        seconds before you. No booking was created and nothing was charged. Your study brief is kept.
      </p>
      <div className="mt-4 text-[11px] font-bold uppercase tracking-wider text-slate-500">Hao Lam&apos;s next free slots</div>
      <div className="mt-2 grid grid-cols-3 gap-2">
        {alternatives.map((a, i) => (
          <button
            key={a.label}
            className={`rounded-xl border-2 px-2 py-2 text-left cursor-pointer ${i === 1 ? "border-slate-900 bg-slate-50" : "border-slate-200 hover:border-slate-300"}`}
          >
            <div className="text-xs font-extrabold text-slate-900">{a.label}</div>
            <div className="text-[10px] font-bold text-amber-700">{a.tag}</div>
          </button>
        ))}
      </div>
      <p className="mt-3 text-[11px] text-slate-500 font-mono">409 Conflict · POST /api/bookings · ref bk_7Hq2</p>
    </Modal>
  );
}

/* UC-03 main step 5–6: 201 Created */
export function BookingConfirmed() {
  const checks = [
    { icon: CalendarTick, label: "Added to your Google Calendar" },
    { icon: Notification, label: "Hao Lam notified and calendar synced" },
    { icon: Document, label: "Study brief attached (3 answers)" },
  ];
  return (
    <div className="min-h-screen bg-slate-50 py-10 px-4">
      <div className="max-w-2xl mx-auto">
        <div className="rounded-2xl bg-white border border-slate-200 shadow-sm overflow-hidden">
          <div className="bg-emerald-600 text-white px-6 py-6 flex items-center gap-4">
            <span className="w-12 h-12 rounded-2xl bg-white/15 flex items-center justify-center">
              <TickCircle size={28} weight="Filled" />
            </span>
            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-emerald-100">Booking #BK-2041 · Confirmed</div>
              <h1 className="text-2xl font-black tracking-tight">You&apos;re booked with Hao Lam</h1>
            </div>
          </div>
          <div className="p-6 grid sm:grid-cols-2 gap-6">
            <dl className="space-y-3 text-sm">
              <div className="flex items-start gap-3">
                <Calendar size={18} className="text-slate-500 mt-0.5" />
                <div><dt className="text-[11px] text-slate-500 font-bold uppercase">When</dt><dd className="font-bold text-slate-900">Sat, Oct 24 · 14:00–15:00</dd></div>
              </div>
              <div className="flex items-start gap-3">
                <Clock size={18} className="text-slate-500 mt-0.5" />
                <div><dt className="text-[11px] text-slate-500 font-bold uppercase">Duration</dt><dd className="font-bold text-slate-900">60 minutes</dd></div>
              </div>
              <div className="flex items-start gap-3">
                <LinkIcon size={18} className="text-slate-500 mt-0.5" />
                <div>
                  <dt className="text-[11px] text-slate-500 font-bold uppercase">Shared workspace</dt>
                  <dd className="font-mono text-xs font-bold text-indigo-700">Room #CS162-8821 · opens 13:50</dd>
                </div>
              </div>
            </dl>
            <ul className="space-y-2.5">
              {checks.map((c) => {
                const Icon = c.icon;
                return (
                  <li key={c.label} className="flex items-center gap-2.5 text-xs font-semibold text-slate-800 p-2.5 rounded-xl bg-emerald-50 border border-emerald-200">
                    <Icon size={16} className="text-emerald-700" />
                    {c.label}
                  </li>
                );
              })}
            </ul>
          </div>
          <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-slate-500">Study room opens 10 minutes before start.</span>
            <div className="flex gap-2">
              <button className={btn.secondary}><CalendarAdd size={14} /> Download .ics</button>
              <Link href="/study-room" className={btn.primary}><Notes size={14} /> Join workspace <ArrowRight size={14} /></Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

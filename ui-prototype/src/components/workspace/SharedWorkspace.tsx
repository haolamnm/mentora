"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import {
  ArrowLeft,
  ShieldTick,
  Clock,
  CloseSquare,
  Document,
  Lock,
  TextBold,
  TextItalic,
  TextUnderline,
  Code,
  Undo,
  Redo,
  PenTool,
  Eraser,
  Shapes,
  TextTool,
  WifiOff,
  Refresh,
  TickCircle,
  Flash,
  Calendar,
  Hashtag,
  Magicpen,
  ShieldCross,
  Forbidden,
} from "reicon-react";
import { Banner, MeowtorAvatar, StudyBoosterBadge, Toast, btn } from "@/components/ui/Proto";

export type WorkspaceMode = "live" | "refusal" | "off-topic" | "whiteboard" | "disconnected" | "reconnected" | "unauthorized" | "archived";

const MENTOR = { name: "Hao Lam", initials: "HL", color: "#d97706", ring: "ring-amber-400", bg: "bg-amber-600" };
const ME = { name: "Anh Tri", initials: "AT", color: "#2563eb", ring: "ring-blue-400", bg: "bg-blue-600" };

/* ------------------------------------------------------------------ */
/* Header                                                              */
/* ------------------------------------------------------------------ */

function StatusPill({ mode }: { mode: WorkspaceMode }) {
  if (mode === "archived") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-slate-200 border border-slate-300 text-slate-700 text-[11px] font-bold">
        <Lock size={12} weight="Filled" /> Archived · read-only
      </span>
    );
  }
  if (mode === "disconnected") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-100 border border-amber-300 text-amber-950 text-[11px] font-bold">
        <Refresh size={12} className="animate-spin" /> Reconnecting…
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-300 text-emerald-900 text-[11px] font-bold">
      <span className="relative flex w-2 h-2">
        <span className="absolute inline-flex h-full w-full rounded-full bg-emerald-500 opacity-75 animate-ping" />
        <span className="relative inline-flex w-2 h-2 rounded-full bg-emerald-500" />
      </span>
      Live · 2 editing
    </span>
  );
}

function Presence({ mode }: { mode: WorkspaceMode }) {
  const archived = mode === "archived";
  const partnerAway = mode === "disconnected";
  return (
    <div className="flex items-center gap-1" aria-label="Participants">
      {[MENTOR, ME].map((p, i) => {
        const dim = archived || (partnerAway && i === 0);
        return (
          <span
            key={p.initials}
            title={`${p.name}${dim ? " (not connected)" : " (editing)"}`}
            className={`w-8 h-8 rounded-full ring-2 flex items-center justify-center text-[11px] font-black text-white ${
              dim ? "bg-slate-400 ring-slate-300" : `${p.bg} ${p.ring}`
            }`}
          >
            {p.initials}
          </span>
        );
      })}
    </div>
  );
}

function Header({ mode }: { mode: WorkspaceMode }) {
  const archived = mode === "archived";
  return (
    <header className="bg-white border-b border-slate-200 px-4 sm:px-6 py-3">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3 min-w-0">
          <Link
            href={archived ? "/dashboard" : "/booking"}
            className="text-slate-500 hover:text-slate-900 transition-colors text-xs font-bold flex items-center gap-1.5"
          >
            <ArrowLeft size={14} />
            <span>{archived ? "My sessions" : "Leave room"}</span>
          </Link>
          <div className="h-6 w-px bg-slate-200" />
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="text-sm font-black text-slate-900">CS162 · AVL Tree Rebalancing</h1>
              <StatusPill mode={mode} />
            </div>
            <p className="text-[11px] text-slate-500">
              Room #CS162-8821 · Hao Lam (Mentor) &amp; Anh Tri (Learner)
              {archived && " · Ended Sat 24 Oct 2026, 15:02 · 58 min"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 flex-wrap">
          <Presence mode={mode} />
          <span className="hidden lg:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-[11px] font-bold">
            <ShieldTick size={13} weight="Filled" /> No audio/video recorded
          </span>
          {archived ? (
            <Link href="/post-session" className={btn.gold}>
              <Flash size={14} weight="Filled" /> Open synthesis
            </Link>
          ) : (
            <>
              <span className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-100 border border-slate-200 font-mono text-xs font-bold text-slate-800">
                <Clock size={13} className="text-slate-600" /> 38:15 left
              </span>
              <Link href="/post-session?state=wrapup&as=mentor" className={btn.danger}>
                <CloseSquare size={14} weight="Filled" /> End session &amp; submit notes
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}

/* ------------------------------------------------------------------ */
/* Notes editor                                                        */
/* ------------------------------------------------------------------ */

function RemoteCaret({ who }: { who: typeof MENTOR }) {
  return (
    <span className="relative inline-block w-0 h-[1.25em] align-text-bottom" aria-label={`${who.name}'s cursor`}>
      <span className="absolute left-0 top-0 bottom-0 w-[2px] rounded-full" style={{ background: who.color }} />
      <span
        className="absolute left-0 bottom-full px-1 rounded-sm rounded-bl-none text-[9px] leading-[13px] font-bold text-white whitespace-nowrap"
        style={{ background: who.color }}
      >
        {who.name}
      </span>
    </span>
  );
}

function Toolbar({ mode, tab }: { mode: WorkspaceMode; tab: "notes" | "whiteboard" }) {
  const disabled = mode === "archived";
  const notesTools = [TextBold, TextItalic, TextUnderline, null, Code, Undo, Redo];
  const boardTools = [PenTool, TextTool, Shapes, Eraser, null, Undo, Redo];
  const tools = tab === "notes" ? notesTools : boardTools;
  return (
    <div
      role="toolbar"
      aria-label={tab === "notes" ? "Text formatting" : "Whiteboard tools"}
      aria-disabled={disabled}
      className={`flex items-center gap-1 px-3 py-2 border-b border-slate-200 ${disabled ? "bg-slate-100" : "bg-white"}`}
    >
      {tab === "notes" && (
        <select
          disabled={disabled}
          className="mr-1 px-2 py-1 rounded-md border border-slate-300 bg-white text-[11px] font-bold text-slate-700 disabled:bg-slate-100 disabled:text-slate-400"
          defaultValue="h2"
          aria-label="Text style"
        >
          <option value="p">Paragraph</option>
          <option value="h2">Heading</option>
        </select>
      )}
      {tools.map((Icon, i) =>
        Icon === null ? (
          <span key={i} className="w-px h-5 bg-slate-200 mx-1" />
        ) : (
          <button
            key={i}
            disabled={disabled}
            className={`w-8 h-8 rounded-md flex items-center justify-center ${
              disabled
                ? "text-slate-300 cursor-not-allowed"
                : i === 0 && tab === "whiteboard"
                ? "bg-slate-900 text-white"
                : "text-slate-700 hover:bg-slate-100 cursor-pointer"
            }`}
          >
            <Icon size={16} />
          </button>
        )
      )}
      {tab === "notes" && (
        <button
          disabled={disabled}
          className={`ml-1 px-2 h-8 rounded-md font-mono text-xs font-bold ${disabled ? "text-slate-300" : "text-slate-700 hover:bg-slate-100"}`}
        >
          ∑ LaTeX
        </button>
      )}
      {tab === "whiteboard" && !disabled && (
        <div className="ml-2 flex items-center gap-1.5" aria-label="Pen colour">
          {["#0f172a", "#2563eb", "#d97706", "#dc2626", "#059669"].map((c, i) => (
            <span key={c} className={`w-5 h-5 rounded-full border-2 ${i === 1 ? "border-slate-900" : "border-white"} shadow`} style={{ background: c }} />
          ))}
        </div>
      )}
      <div className="ml-auto text-[11px] font-bold">
        {disabled ? (
          <span className="flex items-center gap-1 text-slate-500"><Lock size={12} weight="Filled" /> Editing disabled</span>
        ) : mode === "disconnected" ? (
          <span className="flex items-center gap-1 text-amber-800"><WifiOff size={13} /> Saving locally</span>
        ) : (
          <span className="flex items-center gap-1 text-emerald-700"><span className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> Synced · 42 ms</span>
        )}
      </div>
    </div>
  );
}

function NotesBody({ mode }: { mode: WorkspaceMode }) {
  const archived = mode === "archived";
  const offline = mode === "disconnected";
  const queued = "decoration-amber-500 decoration-2 underline decoration-dotted underline-offset-4";
  return (
    <article
      className={`px-8 py-6 text-[14px] leading-7 text-slate-800 ${archived ? "bg-slate-50 select-text" : "bg-white"}`}
      aria-label={archived ? "Archived session notes (read-only)" : "Shared session notes"}
    >
      <h2 className="text-lg font-black text-slate-900">1 · When does an AVL tree need rebalancing?</h2>
      <p>
        Each node keeps a <strong>balance factor</strong>. After every insert we walk back up and check it
        {!archived && !offline && <RemoteCaret who={MENTOR} />}:
      </p>
      <div className="my-3 px-4 py-3 rounded-lg bg-indigo-50/60 border border-indigo-100 font-serif text-[17px] text-center text-slate-900">
        BF(<i>n</i>) = <i>h</i>(<i>n</i>.left) − <i>h</i>(<i>n</i>.right) &nbsp;∈ &nbsp;{"{"}−1, 0, 1{"}"}
      </div>
      <h2 className="text-lg font-black text-slate-900 mt-5">2 · The Left-Right case</h2>
      <p>
        <span className="bg-emerald-100/80 rounded-sm">Inserted into the right subtree of a left child</span> → a single right
        rotation is not enough. Mentor&apos;s question: <em>what changes if we first rotate the child?</em>
      </p>
      <ul className="list-disc pl-6 mt-1">
        <li>Step 1: rotate <strong>left</strong> on node 10</li>
        <li>
          Step 2: rotate <strong>right</strong> on node 30
          {!archived && <RemoteCaret who={ME} />}
        </li>
        {offline && (
          <>
            <li className={queued}>Heights must be updated bottom-up: child first, then parent</li>
            <li className={queued}>Check: is the new subtree root&apos;s BF now 0?</li>
          </>
        )}
      </ul>
      <pre className="mt-4 rounded-lg bg-slate-900 text-[12px] leading-6 p-4 font-mono overflow-x-auto">
        <code>
          <span className="text-sky-300">Node</span>
          <span className="text-slate-200">* </span>
          <span className="text-amber-300">rotateRight</span>
          <span className="text-slate-200">(</span>
          <span className="text-sky-300">Node</span>
          <span className="text-slate-200">* y) {"{"}</span>
          {"\n"}
          <span className="text-slate-200">{"  "}</span>
          <span className="text-sky-300">Node</span>
          <span className="text-slate-200">* x = y-&gt;left;</span>
          {"\n"}
          <span className="text-slate-500">{"  "}{"// TODO (Anh Tri): finish the pointer rewiring yourself"}</span>
          {"\n"}
          <span className="text-slate-200">{"}"}</span>
        </code>
      </pre>
      <div className="mt-4 space-y-1.5 text-[13px]">
        <TagLine tag="flashcard" by={ME}>What is the allowed BF range? :: {"{"}−1, 0, 1{"}"}</TagLine>
        <TagLine tag="quiz" by={MENTOR}>Insert 30, 10, 20 into an empty AVL tree: which rotation(s) fix it?</TagLine>
        <TagLine tag="flashcard" by={MENTOR}>LR case fix? :: rotate left on the child, then right on the node</TagLine>
      </div>
      {offline && (
        <p className={`mt-3 ${queued}`}>Note to self: retry LeetCode #110 tonight using the height helper.</p>
      )}
    </article>
  );
}

function TagLine({ tag, by, children }: { tag: "flashcard" | "quiz"; by: typeof MENTOR; children: ReactNode }) {
  return (
    <p className="flex items-start gap-2">
      <span
        className={`flex-shrink-0 px-1.5 rounded font-mono text-[11px] font-bold leading-5 ${
          tag === "flashcard" ? "bg-violet-100 text-violet-800" : "bg-sky-100 text-sky-800"
        }`}
      >
        #{tag}
      </span>
      <span className="flex-1">{children}</span>
      <span className="text-[10px] font-bold leading-5" style={{ color: by.color }}>{by.initials}</span>
    </p>
  );
}

function Whiteboard() {
  return (
    <div className="relative bg-white" style={{ backgroundImage: "radial-gradient(#e2e8f0 1px, transparent 1px)", backgroundSize: "20px 20px" }}>
      <svg viewBox="0 0 760 430" className="w-full h-[430px]" role="img" aria-label="Shared whiteboard: AVL left-right rotation sketch">
        {/* Before (indigo, student) */}
        <g stroke="#2563eb" strokeWidth="3" fill="none" strokeLinecap="round">
          <path d="M150 95 L105 160" />
          <path d="M110 190 L150 255" />
          <circle cx="160" cy="75" r="26" />
          <circle cx="95" cy="180" r="26" />
          <circle cx="160" cy="275" r="26" />
        </g>
        <g fill="#2563eb" fontFamily="ui-monospace, monospace" fontSize="18" fontWeight="700" textAnchor="middle">
          <text x="160" y="81">30</text>
          <text x="95" y="186">10</text>
          <text x="160" y="281">20</text>
        </g>
        <text x="200" y="70" fill="#dc2626" fontFamily="cursive" fontSize="20">BF = +2 !</text>
        {/* Arrow (mentor, emerald) */}
        <g stroke="#d97706" strokeWidth="3" fill="none" strokeLinecap="round">
          <path d="M290 180 C 340 150, 380 150, 430 180" />
          <path d="M418 166 L432 181 L414 190" />
        </g>
        <text x="300" y="140" fill="#d97706" fontFamily="cursive" fontSize="18">rotate L, then R</text>
        {/* After (emerald, mentor) */}
        <g stroke="#d97706" strokeWidth="3" fill="none" strokeLinecap="round">
          <path d="M585 110 L535 175" />
          <path d="M615 110 L665 175" />
          <circle cx="600" cy="85" r="26" />
          <circle cx="525" cy="195" r="26" />
          <circle cx="675" cy="195" r="26" />
        </g>
        <g fill="#d97706" fontFamily="ui-monospace, monospace" fontSize="18" fontWeight="700" textAnchor="middle">
          <text x="600" y="91">20</text>
          <text x="525" y="201">10</text>
          <text x="675" y="201">30</text>
        </g>
        <text x="520" y="270" fill="#0f172a" fontFamily="cursive" fontSize="18">all BF ∈ {"{"}-1, 0, 1{"}"} ✓</text>
        {/* Student highlight */}
        <path d="M60 330 C 200 318, 360 342, 470 326" stroke="#38bdf8" strokeOpacity="0.4" strokeWidth="16" fill="none" strokeLinecap="round" />
        <text x="70" y="336" fill="#0f172a" fontFamily="cursive" fontSize="17">Q: why can&apos;t one right rotation fix it?</text>
        {/* Mentor pointer */}
        <g transform="translate(640 300)">
          <path d="M0 0 L0 22 L6 16 L11 27 L15 25 L10 14 L18 14 Z" fill="#d97706" stroke="white" strokeWidth="1.5" />
          <rect x="18" y="22" rx="3" width="58" height="18" fill="#d97706" />
          <text x="47" y="35" fill="white" fontSize="11" fontWeight="700" textAnchor="middle" fontFamily="Inter, sans-serif">Hao Lam</text>
        </g>
      </svg>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Meowtor dock                                                        */
/* ------------------------------------------------------------------ */

const CAPTURED = [
  { tag: "flashcard", text: "What is the allowed BF range? :: {−1, 0, 1}", by: ME },
  { tag: "quiz", text: "Insert 30, 10, 20 into an empty AVL tree: which rotation(s) fix it?", by: MENTOR },
  { tag: "flashcard", text: "LR case fix? :: rotate left on the child, then right on the node", by: MENTOR },
] as const;

function DockNotice({ tone, icon, title, children }: { tone: "refuse" | "policy"; icon: ReactNode; title: string; children: ReactNode }) {
  return (
    <div
      role="alert"
      className={`rounded-xl px-3 py-2.5 text-xs leading-relaxed ${
        tone === "refuse" ? "bg-amber-50 border-2 border-amber-400 text-slate-800" : "bg-slate-100 border border-slate-300 text-slate-800"
      }`}
    >
      <div className={`flex items-center gap-1.5 text-[11px] font-black mb-1 ${tone === "refuse" ? "text-amber-900" : "text-slate-800"}`}>
        {icon} {title}
      </div>
      {children}
    </div>
  );
}

function MeowtorDock({ mode }: { mode: WorkspaceMode }) {
  const actions = [
    { label: "Format as LaTeX", icon: <span className="font-mono">∑</span> },
    { label: "Format as code", icon: <Code size={12} /> },
    { label: "Tag #flashcard", icon: <Hashtag size={12} /> },
    { label: "Tag #quiz", icon: <Hashtag size={12} /> },
  ];
  const command = mode === "refusal" ? "write rotateLeft for me" : mode === "off-topic" ? "write a mean message to my classmate" : "";
  return (
    <aside aria-label="Meowtor passive dock" className="flex flex-col bg-[#FFFDF5] border-l border-amber-200 min-h-0">
      <div className="px-4 py-3 border-b border-amber-200">
        <div className="flex items-center gap-2.5">
          <MeowtorAvatar size={34} />
          <div>
            <div className="text-sm font-black text-slate-900">Meowtor</div>
            <StudyBoosterBadge label="Study booster · formats & tags only" />
          </div>
        </div>
        <p className="mt-2 text-[11px] text-slate-600 leading-relaxed">
          <strong>Hao Lam is your teacher here.</strong> Captured items become your flashcards after the session.
        </p>
      </div>

      <div className="px-4 pt-3">
        <div className="text-[10px] font-bold uppercase tracking-wider text-amber-800 mb-1.5">Quick actions on selection</div>
        <div className="grid grid-cols-2 gap-1.5">
          {actions.map((a) => (
            <button
              key={a.label}
              className="px-2 py-1.5 rounded-lg bg-white border border-amber-300 text-[11px] font-bold text-amber-950 hover:bg-amber-50 cursor-pointer flex items-center justify-center gap-1"
            >
              {a.icon} {a.label}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3">
        {mode === "refusal" && (
          <DockNotice tone="refuse" icon={<ShieldCross size={14} weight="Filled" />} title="Not something I do">
            I only format and tag — ask Hao Lam to walk you through it.
            <div className="mt-1 text-[10px] text-slate-500">Nothing was sent for solving. The refusal is logged without your text.</div>
          </DockNotice>
        )}
        {mode === "off-topic" && (
          <DockNotice tone="policy" icon={<Forbidden size={14} />} title="Outside study scope">
            That request breaks the community guidelines, so it was removed. The dock only formats and tags your CS162 notes.
          </DockNotice>
        )}
        {mode === "live" && (
          <div className="flex items-center gap-1.5 text-[11px] text-slate-600 rounded-lg bg-white border border-amber-200 px-2.5 py-1.5">
            <Magicpen size={13} className="text-amber-700" /> Formatted 1 formula and 1 code block · 2 min ago
          </div>
        )}
        <div>
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-[10px] font-bold uppercase tracking-wider text-amber-800">Captured for review</span>
            <span className="text-[10px] font-bold text-slate-500">{CAPTURED.length} items</span>
          </div>
          <ul className="space-y-1.5">
            {CAPTURED.map((c) => (
              <li key={c.text} className="rounded-lg bg-white border border-slate-200 px-2.5 py-2 text-[11px] leading-snug text-slate-800">
                <span
                  className={`mr-1 px-1 rounded font-mono text-[10px] font-bold ${
                    c.tag === "flashcard" ? "bg-violet-100 text-violet-800" : "bg-sky-100 text-sky-800"
                  }`}
                >
                  #{c.tag}
                </span>
                {c.text}
                <span className="ml-1 text-[10px] font-bold" style={{ color: c.by.color }}>· {c.by.name}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="px-4 py-3 border-t border-amber-200 bg-white/70">
        <label
          className={`flex items-center gap-2 rounded-xl border bg-white px-3 py-2 ${
            command ? "border-amber-500 ring-1 ring-amber-400" : "border-amber-300"
          }`}
        >
          <span className="text-[11px] font-bold text-amber-800 font-mono">/</span>
          <input
            className="flex-1 min-w-0 bg-transparent text-xs text-slate-900 placeholder:text-slate-400 focus:outline-none"
            placeholder="format this as a matrix · tag #quiz"
            defaultValue={command}
            aria-label="Meowtor dock command"
          />
        </label>
        <p className="mt-1.5 text-[10px] text-slate-500">Commands only: format or tag. Meowtor doesn&apos;t explain or solve.</p>
      </div>
    </aside>
  );
}

function Unauthorized() {
  return (
    <div className="min-h-[calc(100vh-64px)] bg-slate-100 flex items-center justify-center p-6">
      <div className="max-w-md w-full rounded-2xl bg-white border border-slate-200 p-8 text-center shadow-sm">
        <span className="mx-auto w-14 h-14 rounded-2xl bg-slate-900 text-white flex items-center justify-center">
          <Lock size={26} weight="Filled" />
        </span>
        <div className="mt-4 text-[11px] font-mono font-bold text-slate-500">403 · Forbidden</div>
        <h1 className="mt-1 text-xl font-black text-slate-900">This workspace is private to its two participants</h1>
        <p className="mt-2 text-sm text-slate-600 leading-relaxed">
          Room #CS162-8821 belongs to another booking, so no notes or whiteboard content were loaded. If you were invited,
          sign in with the account that made the booking.
        </p>
        <div className="mt-6 flex justify-center gap-2">
          <Link href="/booking" className={btn.secondary}>My bookings</Link>
          <Link href="/discover" className={btn.primary}>Find a mentor</Link>
        </div>
      </div>
    </div>
  );
}

function ArchivedSide() {
  return (
    <aside className="flex flex-col gap-4 bg-slate-50 border-l border-slate-200 p-4">
      <div className="rounded-xl bg-white border border-slate-200 p-4">
        <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">Session record</div>
        <dl className="mt-2 text-xs space-y-1.5">
          <div className="flex justify-between"><dt className="text-slate-500">Ended</dt><dd className="font-bold text-slate-900">Sat 24 Oct, 15:02</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Duration</dt><dd className="font-bold text-slate-900">58 min</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Last edit</dt><dd className="font-bold text-slate-900">Hao Lam · 15:01</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Snapshot</dt><dd className="font-mono font-bold text-slate-900">v18</dd></div>
        </dl>
      </div>
      <div className="rounded-xl bg-[#FFFDF5] border border-amber-300 p-4">
        <div className="flex items-center gap-2">
          <MeowtorAvatar size={28} />
          <div className="text-sm font-black text-slate-900">Study synthesis ready</div>
        </div>
        <ul className="mt-3 text-xs text-slate-700 space-y-1.5">
          <li className="flex items-center gap-1.5"><TickCircle size={13} weight="Filled" className="text-emerald-600" /> 3 concept takeaways</li>
          <li className="flex items-center gap-1.5"><Calendar size={13} className="text-indigo-600" /> 3-day study plan</li>
          <li className="flex items-center gap-1.5"><Flash size={13} weight="Filled" className="text-amber-600" /> Flashcards &amp; quiz from 2 #flashcard · 1 #quiz tags</li>
        </ul>
        <Link href="/post-session" className={`${btn.gold} w-full mt-4`}>
          <Flash size={14} weight="Filled" /> Open synthesis
        </Link>
      </div>
      <p className="text-[11px] text-slate-500 leading-relaxed">
        Archived notes are frozen so both of you keep the same record. Copy text freely; to keep studying, use the
        synthesis or book a follow-up.
      </p>
    </aside>
  );
}

/* ------------------------------------------------------------------ */
/* Shell                                                               */
/* ------------------------------------------------------------------ */

export default function SharedWorkspace({ mode }: { mode: WorkspaceMode }) {
  const archived = mode === "archived";
  const tab: "notes" | "whiteboard" = mode === "whiteboard" ? "whiteboard" : "notes";
  if (mode === "unauthorized") return <Unauthorized />;

  return (
    <div className={`min-h-[calc(100vh-64px)] flex flex-col ${archived ? "bg-slate-100" : "bg-slate-50"}`}>
      <Header mode={mode} />

      {mode === "disconnected" && (
        <Banner
          role="alert"
          tone="warning"
          className="rounded-none border-x-0 border-t-0"
          icon={<WifiOff size={16} />}
          title="Reconnecting… your edits are saved on this device"
          action={<span className="px-2.5 py-1 rounded-lg bg-white border border-amber-300 text-[11px] font-bold">3 edits queued</span>}
        >
          Lost connection to the live sync server (attempt 2 · retrying in 4 s). Keep typing: queued edits will merge with
          Hao Lam&apos;s changes automatically.
        </Banner>
      )}
      {archived && (
        <Banner
          tone="neutral"
          className="rounded-none border-x-0 border-t-0"
          icon={<Lock size={16} weight="Filled" />}
          title="This session has ended. Notes are archived and read-only."
        >
          Snapshot saved Sat 24 Oct 2026, 15:02. Live editing, the whiteboard and Meowtor are switched off.
        </Banner>
      )}

      <div className={`flex-1 grid grid-cols-1 lg:grid-cols-[1fr_340px] min-h-0 ${archived ? "" : ""}`}>
        <section className={`flex flex-col min-h-0 ${archived ? "opacity-[0.97]" : ""}`}>
          <div className={`flex items-center gap-1 px-3 pt-2 border-b border-slate-200 ${archived ? "bg-slate-100" : "bg-slate-50"}`} role="tablist">
            {[
              { id: "notes", label: "Shared notes", icon: Document },
              { id: "whiteboard", label: "Whiteboard", icon: PenTool },
            ].map((t) => {
              const Icon = t.icon;
              const active = tab === t.id;
              return (
                <span
                  key={t.id}
                  role="tab"
                  aria-selected={active}
                  className={`px-3 py-2 rounded-t-lg text-xs font-bold flex items-center gap-1.5 border border-b-0 ${
                    active ? "bg-white border-slate-200 text-slate-900" : "border-transparent text-slate-500"
                  }`}
                >
                  <Icon size={14} /> {t.label}
                </span>
              );
            })}
          </div>
          <Toolbar mode={mode} tab={tab} />
          <div className={`flex-1 overflow-y-auto ${archived ? "bg-slate-50" : "bg-white"}`}>
            {tab === "whiteboard" ? <Whiteboard /> : <NotesBody mode={mode} />}
          </div>
          <footer className={`px-4 py-1.5 border-t border-slate-200 text-[11px] font-semibold flex justify-between ${archived ? "bg-slate-200 text-slate-600" : "bg-slate-50 text-slate-500"}`}>
            <span>
              {archived ? "Read-only snapshot v18" : mode === "disconnected" ? "Offline · 3 edits queued locally" : "WYSIWYG · Markdown shortcuts on · LaTeX & code auto-format"}
            </span>
            <span>{archived ? "1,284 words · 2 authors" : "Private to Hao Lam & Anh Tri"}</span>
          </footer>
        </section>

        {archived ? <ArchivedSide /> : <MeowtorDock mode={mode} />}
      </div>

      {mode === "reconnected" && (
        <Toast
          tone="success"
          icon={<TickCircle size={16} weight="Filled" />}
          title="Back online — 3 edits synced"
          body="Your queued edits converged with Hao Lam's changes automatically. Nothing was overwritten."
        />
      )}
    </div>
  );
}

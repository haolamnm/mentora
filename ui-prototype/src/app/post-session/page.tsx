"use client";

import Link from "next/link";
import { useState } from "react";
import {
  ArrowLeft,
  Flash,
  DocumentDownload,
  Restart,
  TickCircle,
  Star,
  Calendar,
  Cards,
  Danger,
  Refresh,
  Lock,
  Document,
  Timer,
  ClipboardText,
  NoteRemove,
  Send,
  InfoCircle,
} from "reicon-react";
import { Banner, EmptyState, MeowtorAvatar, StateSwitcher, StudyBoosterBadge, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/**
 * UC-05 Complete Session & Generate Study Synthesis.
 * main        – student receives summary, 3-day plan, flashcards (Hard/Good/Easy), MCQs
 * wrapup      – step 1: mentor submits rough notes
 * mentor-done – step 4: "Session completed. Flashcards created."
 * ai-timeout  – alt 2a: AI timeout/quota → raw notes kept + Regenerate synthesis
 * rate-limited– Meowtor 429 → heuristic standard plan
 * blank-notes – alt 2b: nothing to synthesise → synthesis skipped notice
 */
const STATES = ["main", "wrapup", "mentor-done", "ai-timeout", "rate-limited", "blank-notes"] as const;
type S = (typeof STATES)[number];

const FLASHCARDS = [
  {
    question: "When is a Left-Right (LR) double rotation required in an AVL tree?",
    answer:
      "When a node is inserted into the RIGHT subtree of a LEFT child, giving the ancestor a balance factor of +2. Rotate left on the child first, then right on the ancestor.",
    tag: "AVL balancing",
  },
  {
    question: "Which balance factor values are valid in an AVL tree?",
    answer: "Only {-1, 0, 1}. A value of +2 or -2 triggers a rotation.",
    tag: "Tree invariants",
  },
  {
    question: "What is the time complexity of rotateRight(y)?",
    answer: "O(1): a fixed number of pointer rewires and two height updates.",
    tag: "Complexity",
  },
  {
    question: "Why can't a single rotation fix the LR case?",
    answer: "It just moves the heavy inner subtree to the other side; the height difference stays at 2.",
    tag: "Rotation theory",
  },
];

const MCQS = [
  {
    q: "After inserting 20 into the tree 30 → 10 (left child), which fix is correct?",
    options: ["Single right rotation on 30", "Left on 10, then right on 30", "Single left rotation on 10", "No rotation needed"],
    picked: 1,
    correct: 1,
  },
  {
    q: "Node n has left height 3 and right height 1. Its balance factor is…",
    options: ["−2", "+1", "+2", "0"],
    picked: 0,
    correct: 2,
  },
];

const ADAPTIVE_PLAN = [
  { day: "Day 1 · Sun 25", task: "Re-draw the LR case on paper and label every balance factor", done: true },
  { day: "Day 2 · Mon 26", task: "Trace 3 insertions that trigger RL and LR cases (your weak spot: choosing the case)", done: false },
  { day: "Day 3 · Tue 27", task: "Flashcard review + retake the 4-question quiz before the midterm", done: false },
];

/** UC-05 heuristic fallback (design decision): built only from headings and human-written tags. */
const STANDARD_PLAN = [
  {
    day: "Day 1 · within 24 h · ~20 min",
    task: "Re-read the outline of your top 3 topics (LR case, balance factor, rotation cost), then attempt each of the 2 #flashcard cards you and Hao Lam wrote",
  },
  {
    day: "Day 2 · ~15 min",
    task: "Review only the cards you rated Hard or Good on Day 1, then do the #quiz item for your top 2 topics",
  },
  {
    day: "Day 3 · ~15 min",
    task: "Mixed self-test of all 3 tagged items in shuffled order, then write a one-line self-explanation per topic to bring to your next session",
  },
];

/** Human-written #flashcard items captured in UC-04 (safe to use without the LLM). */
const HUMAN_FLASHCARDS = [
  {
    question: "What is the allowed BF range?",
    answer: "{−1, 0, 1}",
    tag: "#flashcard · Anh Tri",
  },
  {
    question: "LR case fix?",
    answer: "Rotate left on the child, then right on the node.",
    tag: "#flashcard · Hao Lam",
  },
];

/** Human-written #quiz items captured in UC-04. */
const HUMAN_QUIZ = ["Insert 30, 10, 20 into an empty AVL tree: which rotation(s) fix it? (Hao Lam)"];

function SectionTitle({ n, icon, children, right }: { n: number; icon: React.ReactNode; children: React.ReactNode; right?: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-2 pb-2.5 mb-3 border-b border-slate-100">
      <div className="flex items-center gap-2">
        {icon}
        <h2 className="text-xs font-black text-slate-900 uppercase tracking-wider">
          {n}. {children}
        </h2>
      </div>
      {right}
    </div>
  );
}

function RawNotes() {
  return (
    <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 font-mono text-[12px] leading-6 text-slate-700 whitespace-pre-wrap">
      {`# AVL rebalancing (Hao Lam, wrap-up)
- BF = h(left) - h(right), valid {-1,0,1}
- LR case: insert into right subtree of left child
  -> rotate L on child, then R on parent
- Anh Tri mixes up LR vs RL -> practise choosing the case
- rotateRight is O(1)`}
    </div>
  );
}

function Flashcards({ disabled = false, cards = FLASHCARDS }: { disabled?: boolean; cards?: typeof FLASHCARDS }) {
  const [current, setCurrent] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const card = cards[current];
  const next = () => {
    setFlipped(false);
    setCurrent((current + 1) % cards.length);
  };

  if (disabled) {
    return (
      <div className="rounded-xl border-2 border-dashed border-slate-300 bg-slate-50 p-6 text-center">
        <Timer size={22} className="mx-auto text-slate-400" />
        <div className="mt-2 text-sm font-bold text-slate-800">Flashcards are queued</div>
        <p className="text-xs text-slate-500 mt-1">We&apos;ll generate them when Meowtor is available and notify you.</p>
      </div>
    );
  }

  return (
    <>
      <button
        onClick={() => setFlipped(!flipped)}
        className="w-full min-h-[190px] text-left rounded-xl border-2 border-slate-300 bg-white p-5 flex flex-col justify-between cursor-pointer hover:border-slate-400 shadow-2xs transition-all"
        aria-label={flipped ? "Show question" : "Reveal answer"}
      >
        <div className="flex items-center justify-between text-[11px]">
          <span className="px-2 rounded bg-slate-100 text-slate-700 font-bold border border-slate-200">{card.tag}</span>
          <span className="text-slate-500 font-medium flex items-center gap-1">
            <Restart size={12} />
            {flipped ? "Show question" : "Recall first, then reveal"}
          </span>
        </div>
        <div className="my-auto py-3">
          <div className={`text-[10px] uppercase font-bold tracking-wider mb-1 ${flipped ? "text-emerald-800" : "text-amber-900"}`}>
            {flipped ? "Answer" : "Question"}
          </div>
          <p className={flipped ? "text-xs text-slate-800 font-medium leading-relaxed" : "text-sm font-bold text-slate-900 leading-relaxed"}>
            {flipped ? card.answer : card.question}
          </p>
        </div>
        <div className="text-[10px] text-slate-400 text-center pt-2 border-t border-slate-100 font-medium">
          Spaced repetition · next review set by your rating
        </div>
      </button>
      <div className="mt-3 grid grid-cols-3 gap-2" role="group" aria-label="How well did you recall it?">
        <button onClick={next} className="py-2 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-800 text-xs font-bold border border-rose-200 cursor-pointer">
          Hard <span className="font-medium opacity-80">· 1 day</span>
        </button>
        <button onClick={next} className="py-2 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-900 text-xs font-bold border border-amber-200 cursor-pointer">
          Good <span className="font-medium opacity-80">· 3 days</span>
        </button>
        <button onClick={next} className="py-2 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-800 text-xs font-bold border border-emerald-200 cursor-pointer">
          Easy <span className="font-medium opacity-80">· 7 days</span>
        </button>
      </div>
    </>
  );
}

function Quiz() {
  return (
    <div className="space-y-4">
      {MCQS.map((m, qi) => (
        <fieldset key={qi}>
          <legend className="text-xs font-bold text-slate-900 mb-2">
            Q{qi + 1}. {m.q}
          </legend>
          <div className="grid gap-1.5">
            {m.options.map((o, oi) => {
              const isPicked = m.picked === oi;
              const isCorrect = m.correct === oi;
              const style =
                isPicked && isCorrect
                  ? "border-emerald-400 bg-emerald-50 text-emerald-900"
                  : isPicked && !isCorrect
                  ? "border-rose-300 bg-rose-50 text-rose-900"
                  : "border-slate-200 bg-white text-slate-700";
              return (
                <div key={oi} className={`px-3 py-1.5 rounded-lg border text-xs font-medium flex items-center justify-between ${style}`}>
                  <span>
                    {String.fromCharCode(65 + oi)}. {o}
                  </span>
                  {isPicked && (isCorrect ? <TickCircle size={14} weight="Filled" /> : <span className="text-[10px] font-bold">Not quite</span>)}
                </div>
              );
            })}
          </div>
          {m.picked !== m.correct && (
            <div className="mt-1.5 text-[11px] text-slate-600 flex items-start gap-1">
              <MeowtorAvatar size={16} className="mt-px" />
              Which side is taller here, left or right? Re-check the sign before you look at the answer.
            </div>
          )}
        </fieldset>
      ))}
      <p className="text-[11px] text-slate-500">2 of 4 questions shown · score 1/2 so far</p>
    </div>
  );
}

function MentorWrapup({ done }: { done: boolean }) {
  return (
    <div className="max-w-3xl mx-auto">
      {done && (
        <Banner tone="success" icon={<TickCircle size={16} weight="Filled" />} title="Session completed — revision pack created." className="mb-5">
          Anh Tri has been notified: &ldquo;Your revision pack from Hao Lam is ready.&rdquo; The session notes are now archived
          and read-only.
        </Banner>
      )}
      <div className="rounded-2xl border border-slate-200 bg-white shadow-2xs overflow-hidden">
        <div className="px-6 py-5 border-b border-slate-100 flex items-start justify-between gap-4">
          <div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-amber-700">Mentor wrap-up · Booking #BK-2041</div>
            <h1 className="text-xl font-black text-slate-900 mt-0.5">End session &amp; submit notes</h1>
            <p className="text-xs text-slate-600 mt-1">
              Meowtor turns these notes plus the shared notepad into a summary, 3-day plan, quiz and flashcards for Anh Tri.
            </p>
          </div>
          <StudyBoosterBadge label="Study booster · generated from your session notes" />
        </div>
        <div className="p-6 grid md:grid-cols-[1fr_220px] gap-6">
          <label className="block">
            <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">Your rough notes</span>
            <textarea
              rows={9}
              readOnly={done}
              defaultValue={`- Covered BF definition, LR + RL cases\n- Anh Tri mixes up LR vs RL: needs practice choosing the case\n- He wrote rotateRight himself (pointer order correct on 2nd try)\n- Next time: deletion cases`}
              className="w-full px-3.5 py-2.5 rounded-lg bg-slate-50 border border-slate-300 text-slate-900 text-xs leading-relaxed font-medium focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900 read-only:text-slate-500"
            />
          </label>
          <div className="space-y-3 text-xs">
            <div className="rounded-xl bg-slate-50 border border-slate-200 p-3">
              <div className="font-bold text-slate-900 flex items-center gap-1.5"><Document size={14} /> Also included</div>
              <ul className="mt-1.5 space-y-1 text-slate-600">
                <li>Shared notepad · 1,284 words</li>
                <li>Whiteboard · 2 sketches</li>
                <li>Captured tags · 2 #flashcard, 1 #quiz</li>
                <li>Study brief · 3 answers</li>
              </ul>
            </div>
            <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-emerald-900 font-semibold flex items-start gap-1.5">
              <Lock size={14} weight="Filled" className="mt-0.5 flex-shrink-0" /> Only text is sent. No audio or video exists to send.
            </div>
          </div>
        </div>
        <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex justify-end gap-2">
          {done ? (
            <>
              <Link href="/session/archived" className={btn.secondary}><Lock size={14} /> View archived notes</Link>
              <Link href="/mentor/analytics" className={btn.primary}>Back to mentor dashboard</Link>
            </>
          ) : (
            <>
              <Link href="/study-room" className={btn.secondary}>Back to session</Link>
              <Link href="/post-session?state=mentor-done&as=mentor" className={btn.primary}><Send size={14} /> Submit &amp; generate synthesis</Link>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default function PostSessionPage() {
  const state = useUiState(STATES, "main") as S;
  const [planDone, setPlanDone] = useState(ADAPTIVE_PLAN.map((p) => p.done));

  const switcher = (
    <StateSwitcher
      current={state}
      states={[
        { id: "main", label: "Main 5–6 · Student synthesis" },
        { id: "wrapup", label: "Main 1 · Mentor wrap-up" },
        { id: "mentor-done", label: "Main 4 · Completed" },
        { id: "ai-timeout", label: "Alt 2a · AI timeout" },
        { id: "rate-limited", label: "Alt · Meowtor 429" },
        { id: "blank-notes", label: "Alt 2b · Blank notes" },
      ]}
    />
  );

  if (state === "wrapup" || state === "mentor-done") {
    return (
      <div className="min-h-screen bg-slate-50 py-8 px-4">
        <MentorWrapup done={state === "mentor-done"} />
        {switcher}
      </div>
    );
  }

  const degraded = state === "ai-timeout" || state === "rate-limited";

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 py-6 px-4 sm:px-6 lg:px-8">
      {switcher}
      <div className="max-w-5xl mx-auto">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <Link href="/session/archived" className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900">
            <ArrowLeft size={14} />
            <span>Archived session notes</span>
          </Link>
          <span className="text-xs px-2.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-300 font-bold flex items-center gap-1">
            <Lock size={12} weight="Filled" /> Session archived · Sat 24 Oct, 15:02
          </span>
        </div>

        {/* Status banner per flow */}
        {state === "main" && (
          <div className="rounded-2xl border border-amber-300 bg-[#FFFDF5] p-5 sm:p-6 shadow-2xs mb-6 flex flex-col sm:flex-row items-center justify-between gap-5">
            <div className="flex items-center gap-4">
              <MeowtorAvatar size={56} className="border-2" />
              <div>
                <div className="flex flex-wrap items-center gap-2 mb-1">
                  <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-900 text-xs font-bold border border-amber-300">Post-session synthesis</span>
                  <StudyBoosterBadge label="Study booster · generated from your session notes" />
                </div>
                <h1 className="text-xl sm:text-2xl font-black text-slate-900">New flashcards ready to review in your deck!</h1>
                <p className="text-xs text-slate-600 mt-0.5 font-medium">
                  Built from your notes with <strong className="text-slate-900">Hao Lam (CS162)</strong>. Practice material, not answers to graded work.
                </p>
              </div>
            </div>
            <button className={btn.secondary}>
              <DocumentDownload size={14} /> Download PDF
            </button>
          </div>
        )}
        {state === "ai-timeout" && (
          <Banner
            role="alert"
            tone="danger"
            className="mb-6"
            icon={<Danger size={16} weight="Filled" />}
            title="We couldn't generate your study synthesis"
            action={
              <button className={btn.primary}>
                <Refresh size={14} /> Regenerate synthesis
              </button>
            }
          >
            Meowtor timed out after 30 s. Your session is archived and your notes are safe below; nothing was lost and your
            booking is unaffected.
          </Banner>
        )}
        {state === "rate-limited" && (
          <Banner
            tone="meowtor"
            className="mb-6"
            icon={<MeowtorAvatar size={30} className="border-0" />}
            title="Meowtor is catching its breath — using a standard plan"
            action={
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white border border-amber-300 text-[11px] font-bold text-amber-900">
                <Timer size={13} /> Personalised plan in ~10 min
              </span>
            }
          >
            Too many synthesis requests right now (HTTP 429, retried twice). You get a standard plan built only from your
            headings and the #flashcard / #quiz items you and Hao Lam wrote. Meowtor will refine it when available, and
            your card ratings are kept.
          </Banner>
        )}

        {state === "blank-notes" ? (
          <EmptyState
            icon={<NoteRemove size={26} />}
            title="Synthesis skipped: there were no notes to work from"
            body={
              <>
                Hao Lam&apos;s wrap-up was empty and the shared notepad had no content, so Meowtor had nothing to summarise.
                The session is still archived and counts toward your study hours.
              </>
            }
            actions={
              <>
                <Link href="/review" className={btn.primary}><Star size={14} weight="Filled" /> Rate this session</Link>
                <Link href="/booking" className={btn.secondary}><Calendar size={14} /> Book a follow-up</Link>
              </>
            }
          />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 space-y-5">
              {/* 1. Summary */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <SectionTitle
                  n={1}
                  icon={<Flash size={16} className="text-amber-600" weight="Filled" />}
                  right={degraded ? <span className="text-[10px] font-bold text-slate-500">Raw notes · preserved</span> : <span className="text-[10px] text-slate-500 font-mono">3 takeaways</span>}
                >
                  {degraded ? "Your session notes" : "Concept summary"}
                </SectionTitle>
                {degraded ? (
                  <RawNotes />
                ) : (
                  <div className="space-y-2.5 text-xs leading-relaxed">
                    {[
                      ["The balance factor rule", "BF = h(left) − h(right). Rebalancing starts the moment a node reaches ±2."],
                      ["Left-Right needs two rotations", "Inside-grandchild insertions bend the heavy path; rotate the child left, then the parent right."],
                      ["Rotations are O(1)", "Only three pointers move and two heights update, regardless of tree size."],
                    ].map(([t, d], i) => (
                      <div key={i} className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                        <div className="font-bold text-slate-900">#{i + 1} {t}</div>
                        <p className="text-slate-600">{d}</p>
                      </div>
                    ))}
                  </div>
                )}
              </section>

              {/* 2. Plan */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <SectionTitle
                  n={2}
                  icon={<Calendar size={16} className="text-indigo-600" />}
                  right={
                    state === "rate-limited" ? (
                      <span className="text-[10px] font-bold bg-slate-100 border border-slate-300 text-slate-700 px-2 py-0.5 rounded-full">Standard plan · heuristic · Meowtor will refine it</span>
                    ) : state === "ai-timeout" ? null : (
                      <span className="text-[10px] font-bold bg-indigo-50 border border-indigo-200 text-indigo-800 px-2 py-0.5 rounded-full">Adaptive · targets your weak spot</span>
                    )
                  }
                >
                  3-day study plan
                </SectionTitle>
                {state === "ai-timeout" ? (
                  <p className="text-xs text-slate-500 flex items-center gap-1.5"><InfoCircle size={14} /> Appears after you regenerate the synthesis.</p>
                ) : (
                  <div className="space-y-2">
                    {(state === "rate-limited" ? STANDARD_PLAN.map((p) => ({ ...p, done: false })) : ADAPTIVE_PLAN).map((t, idx) => {
                      const done = state === "rate-limited" ? false : planDone[idx];
                      return (
                        <button
                          key={idx}
                          onClick={() => setPlanDone(planDone.map((v, i) => (i === idx ? !v : v)))}
                          className={`w-full text-left p-3 rounded-xl border flex items-center gap-2.5 cursor-pointer ${
                            done ? "bg-emerald-50 border-emerald-200" : "bg-slate-50 border-slate-200 hover:border-slate-300"
                          }`}
                        >
                          <span className={`w-4 h-4 rounded flex items-center justify-center ${done ? "bg-emerald-600 text-white" : "border border-slate-300 bg-white"}`}>
                            {done && <TickCircle size={12} weight="Filled" />}
                          </span>
                          <span>
                            <span className="block text-[11px] font-bold text-slate-900">{t.day}</span>
                            <span className={`block text-xs ${done ? "line-through text-slate-400" : "font-medium text-slate-800"}`}>{t.task}</span>
                          </span>
                        </button>
                      );
                    })}
                  </div>
                )}
              </section>
            </div>

            <div className="lg:col-span-5 space-y-5">
              {/* 3. Flashcards */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <SectionTitle
                  n={3}
                  icon={<Cards size={16} className="text-amber-600" weight="Filled" />}
                  right={
                    state === "rate-limited" ? (
                      <span className="text-[10px] font-bold text-slate-600">2 cards · written in session</span>
                    ) : (
                      !degraded && <span className="text-[10px] font-mono text-slate-600 font-bold">4 cards</span>
                    )
                  }
                >
                  Active-recall flashcards
                </SectionTitle>
                {state === "rate-limited" ? (
                  <Flashcards cards={HUMAN_FLASHCARDS} />
                ) : (
                  <Flashcards disabled={degraded} />
                )}
              </section>

              {/* 4. Quiz */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
                <SectionTitle n={4} icon={<ClipboardText size={16} className="text-violet-600" />}>
                  Diagnostic quiz
                </SectionTitle>
                {state === "rate-limited" ? (
                  <ul className="space-y-1.5">
                    {HUMAN_QUIZ.map((q) => (
                      <li key={q} className="px-3 py-2 rounded-lg border border-slate-200 bg-slate-50 text-xs text-slate-800">
                        <span className="mr-1 px-1 rounded font-mono text-[10px] font-bold bg-sky-100 text-sky-800">#quiz</span>
                        {q}
                      </li>
                    ))}
                    <li className="text-[11px] text-slate-500 flex items-center gap-1.5 pt-1">
                      <InfoCircle size={13} /> Multiple-choice questions are added when Meowtor refines the pack.
                    </li>
                  </ul>
                ) : degraded ? (
                  <p className="text-xs text-slate-500 flex items-center gap-1.5"><InfoCircle size={14} /> Quiz questions are generated with the flashcards.</p>
                ) : (
                  <Quiz />
                )}
              </section>

              <Link href="/review" className={`${btn.primary} w-full py-2.5`}>
                <Star size={14} weight="Filled" /> Rate &amp; review Hao Lam
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

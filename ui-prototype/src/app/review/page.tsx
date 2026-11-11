"use client";

import Link from "next/link";
import { Star, TickCircle, Lock, Danger, MedalStar, InfoCircle, Edit, Calendar } from "reicon-react";
import { Banner, StateSwitcher, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/**
 * UC-08 Rate & Review Mentor
 * main      – rate clarity / patience / punctuality + comment
 * submitted – review stored, average recalculated, badge awarded
 * disabled  – alt 1a: booking not completed → review disabled
 * duplicate – alt 2a: review already exists → existing review returned
 * profanity – comment blocked inline by community-guidelines filter
 */
const STATES = ["main", "submitted", "disabled", "duplicate", "profanity"] as const;

const DIMENSIONS = [
  { id: "clarity", label: "Clarity", hint: "Explanations were easy to follow" },
  { id: "patience", label: "Patience", hint: "Gave me time to think" },
  { id: "punctuality", label: "Punctuality", hint: "Started and ended on time" },
];

function Stars({ value, disabled = false, label }: { value: number; disabled?: boolean; label: string }) {
  return (
    <div className="flex gap-1" role="radiogroup" aria-label={label}>
      {[1, 2, 3, 4, 5].map((v) => (
        <button
          key={v}
          role="radio"
          aria-checked={v === value}
          aria-label={`${v} star${v > 1 ? "s" : ""}`}
          disabled={disabled}
          className={disabled ? "cursor-not-allowed" : "cursor-pointer"}
        >
          <Star size={24} weight="Filled" className={disabled ? "text-slate-200" : v <= value ? "text-amber-500" : "text-slate-200"} />
        </button>
      ))}
    </div>
  );
}

export default function ReviewPage() {
  const state = useUiState(STATES, "main");
  const disabled = state === "disabled";
  const readonly = state === "duplicate" || state === "submitted";
  const scores = disabled ? [0, 0, 0] : state === "duplicate" ? [5, 4, 5] : [5, 5, 4];
  const comment =
    state === "profanity"
      ? "Hao Lam is honestly the best, the AVL stuff finally clicked. The midterm prof is a total ******* though lol"
      : state === "duplicate"
      ? "Explained LR vs RL rotations with a whiteboard sketch that finally made it click. Asked me to explain back before moving on."
      : disabled
      ? ""
      : "Explained LR vs RL rotations with a whiteboard sketch that finally made it click. Patient when I got the pointer order wrong twice.";

  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Session context */}
        <div className="rounded-2xl bg-white border border-slate-200 p-4 flex items-center gap-4 mb-5">
          <span className="w-12 h-12 rounded-xl bg-slate-900 text-white flex items-center justify-center text-sm font-black">HL</span>
          <div className="flex-1 min-w-0">
            <div className="text-sm font-black text-slate-900">Hao Lam · CS162 AVL Tree Rebalancing</div>
            <div className="text-xs text-slate-500 flex items-center gap-1.5">
              <Calendar size={12} /> {disabled ? "Booked for Sat 31 Oct, 14:00" : "Sat 24 Oct, 14:00 · 58 min"} · Booking #{disabled ? "BK-2077" : "BK-2041"}
            </div>
          </div>
          <span
            className={`px-2.5 py-1 rounded-full text-[11px] font-bold border ${
              disabled ? "bg-sky-50 border-sky-300 text-sky-900" : "bg-emerald-50 border-emerald-300 text-emerald-900"
            }`}
          >
            {disabled ? "Confirmed · upcoming" : "Completed"}
          </span>
        </div>

        {state === "submitted" && (
          <Banner tone="success" className="mb-5" icon={<TickCircle size={16} weight="Filled" />} title="Thanks! Your review is live on Hao Lam's profile">
            Hao Lam&apos;s rating is now <strong>4.96</strong> (43 reviews) and he just earned the{" "}
            <strong>Top 5% Mentor in Algorithms</strong> badge.
          </Banner>
        )}
        {state === "duplicate" && (
          <Banner tone="info" className="mb-5" icon={<InfoCircle size={16} />} title="You already reviewed this session">
            Each booking gets one review, so here&apos;s the one you submitted on Sat 24 Oct, 15:20. Nothing new was saved.
          </Banner>
        )}
        {disabled && (
          <Banner tone="neutral" className="mb-5" icon={<Lock size={16} weight="Filled" />} title="Reviews open after the session is completed">
            You can rate Hao Lam once this booking is marked Completed (after Sat 31 Oct, 15:00). We&apos;ll remind you.
          </Banner>
        )}

        <section key={state} className={`rounded-2xl border bg-white shadow-2xs overflow-hidden ${disabled ? "border-slate-200 bg-slate-50" : "border-slate-200"}`}>
          <div className="px-6 pt-6">
            <h1 className="text-xl font-black text-slate-900">{state === "duplicate" ? "Your review" : "Rate your session"}</h1>
            <p className="text-xs text-slate-600 mt-1">Your rating updates the mentor&apos;s public reputation. Be kind and specific.</p>
          </div>

          <div className="px-6 py-5 space-y-4">
            {DIMENSIONS.map((d, i) => (
              <div key={d.id} className="flex items-center justify-between gap-4 py-2 border-b border-slate-100 last:border-0">
                <div>
                  <div className="text-sm font-bold text-slate-900">{d.label}</div>
                  <div className="text-[11px] text-slate-500">{d.hint}</div>
                </div>
                <Stars value={scores[i]} disabled={disabled || readonly} label={d.label} />
              </div>
            ))}

            <label className="block pt-1">
              <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">Comment</span>
              <textarea
                rows={4}
                defaultValue={comment}
                disabled={disabled}
                readOnly={readonly}
                placeholder={disabled ? "Available after the session" : "What helped you most?"}
                aria-invalid={state === "profanity"}
                aria-describedby={state === "profanity" ? "comment-error" : undefined}
                className={`w-full px-3.5 py-2.5 rounded-lg text-xs leading-relaxed font-medium focus:outline-none ${
                  state === "profanity"
                    ? "bg-rose-50 border-2 border-rose-400 text-slate-900"
                    : disabled
                    ? "bg-slate-100 border border-slate-200 text-slate-400"
                    : readonly
                    ? "bg-slate-50 border border-slate-200 text-slate-700"
                    : "bg-slate-50 border border-slate-300 text-slate-900 focus:bg-white focus:ring-1 focus:ring-slate-900"
                }`}
              />
              {state === "profanity" ? (
                <span id="comment-error" role="alert" className="mt-1.5 flex items-start gap-1.5 text-xs font-bold text-rose-700">
                  <Danger size={14} weight="Filled" className="mt-px flex-shrink-0" />
                  Please rephrase — your review contains language that breaks community guidelines.
                </span>
              ) : (
                <span className="mt-1 block text-[11px] text-slate-500 text-right">{comment.length}/500</span>
              )}
            </label>

            {!disabled && (
              <div className="flex flex-wrap gap-1.5">
                {["Clear explanations", "Patient", "On time", "Asks good questions"].map((t, i) => (
                  <span key={t} className={`px-2.5 py-1 rounded-full text-[11px] font-bold border ${i < 3 ? "bg-slate-900 text-white border-slate-900" : "bg-white border-slate-300 text-slate-600"}`}>
                    {i < 3 ? "✓ " : "+ "}
                    {t}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex items-center justify-between gap-3">
            <span className="text-[11px] text-slate-500">Shown publicly with your first name only.</span>
            {state === "submitted" ? (
              <Link href="/dashboard" className={btn.primary}>
                <MedalStar size={14} weight="Filled" /> See my progress
              </Link>
            ) : state === "duplicate" ? (
              <Link href="/profile" className={btn.secondary}>
                <Edit size={14} /> View on profile
              </Link>
            ) : disabled ? (
              <span className={btn.disabled} aria-disabled="true">
                <Lock size={14} /> Review locked
              </span>
            ) : state === "profanity" ? (
              <span className={btn.disabled} aria-disabled="true">Submit review</span>
            ) : (
              <Link href="/review?state=submitted" className={btn.primary}>Submit review</Link>
            )}
          </div>
        </section>
      </div>
      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main 1 · Rate & comment" },
          { id: "submitted", label: "Main 2–3 · Submitted" },
          { id: "disabled", label: "Alt 1a · Not completed" },
          { id: "duplicate", label: "Alt 2a · Duplicate review" },
          { id: "profanity", label: "Alt · Profanity blocked" },
        ]}
      />
    </div>
  );
}

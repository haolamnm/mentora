"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { MessageQuestion } from "reicon-react";

/* ------------------------------------------------------------------ */
/* Meowtor identity                                                    */
/* ------------------------------------------------------------------ */

export function MeowtorAvatar({ size = 28, className = "" }: { size?: number; className?: string }) {
  return (
    <div
      className={`rounded-lg overflow-hidden bg-white border border-amber-400 flex-shrink-0 ${className}`}
      style={{ width: size, height: size }}
    >
      <Image src="/meowtor-avatar.svg" alt="Meowtor" width={size} height={size} className="object-cover" />
    </div>
  );
}

/** Persistent label that frames Meowtor as a pedagogical booster, never an answer engine. */
export function StudyBoosterBadge({ compact = false, label }: { compact?: boolean; label?: string }) {
  return (
    <span
      className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-100 text-amber-950 border border-amber-300 text-[10px] font-bold whitespace-nowrap"
      title="Meowtor is a study booster. It never writes solutions to graded work."
    >
      <MessageQuestion size={11} weight="Filled" className="text-amber-700" />
      {label ?? (compact ? "Asks, never answers" : "Study booster · asks, never answers")}
    </span>
  );
}

/* ------------------------------------------------------------------ */
/* Feedback surfaces                                                   */
/* ------------------------------------------------------------------ */

type Tone = "danger" | "warning" | "info" | "success" | "neutral" | "meowtor";

const toneStyles: Record<Tone, string> = {
  danger: "bg-rose-50 border-rose-300 text-rose-900",
  warning: "bg-amber-50 border-amber-300 text-amber-950",
  info: "bg-sky-50 border-sky-300 text-sky-950",
  success: "bg-emerald-50 border-emerald-300 text-emerald-950",
  neutral: "bg-slate-100 border-slate-300 text-slate-800",
  meowtor: "bg-[#FFFDF5] border-amber-300 text-slate-900",
};

const toneIconStyles: Record<Tone, string> = {
  danger: "bg-rose-600 text-white",
  warning: "bg-amber-500 text-slate-950",
  info: "bg-sky-600 text-white",
  success: "bg-emerald-600 text-white",
  neutral: "bg-slate-600 text-white",
  meowtor: "bg-amber-100 text-amber-800",
};

export function Banner({
  tone,
  icon,
  title,
  children,
  action,
  role = "status",
  className = "",
}: {
  tone: Tone;
  icon?: ReactNode;
  title: ReactNode;
  children?: ReactNode;
  action?: ReactNode;
  role?: "status" | "alert";
  className?: string;
}) {
  return (
    <div
      role={role}
      className={`rounded-xl border px-4 py-3 flex flex-col sm:flex-row sm:items-center gap-3 ${toneStyles[tone]} ${className}`}
    >
      <div className="flex items-start gap-3 flex-1 min-w-0">
        {icon && (
          <span className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 ${toneIconStyles[tone]}`}>
            {icon}
          </span>
        )}
        <div className="min-w-0">
          <div className="text-sm font-extrabold leading-snug">{title}</div>
          {children && <div className="text-xs mt-0.5 leading-relaxed opacity-90">{children}</div>}
        </div>
      </div>
      {action && <div className="flex items-center gap-2 flex-shrink-0">{action}</div>}
    </div>
  );
}

export function Toast({ tone = "success", icon, title, body }: { tone?: Tone; icon?: ReactNode; title: string; body?: string }) {
  return (
    <div role="status" className="fixed top-20 right-6 z-[60] w-[min(360px,calc(100vw-32px))]">
      <div className={`rounded-xl border shadow-lg px-4 py-3 flex items-start gap-3 bg-white ${toneStyles[tone]}`}>
        {icon && (
          <span className={`w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0 ${toneIconStyles[tone]}`}>
            {icon}
          </span>
        )}
        <div>
          <div className="text-xs font-extrabold">{title}</div>
          {body && <div className="text-[11px] mt-0.5 leading-relaxed opacity-90">{body}</div>}
        </div>
      </div>
    </div>
  );
}

export function Modal({
  title,
  icon,
  tone = "neutral",
  children,
  footer,
  labelledBy = "modal-title",
}: {
  title: string;
  icon?: ReactNode;
  tone?: Tone;
  children: ReactNode;
  footer?: ReactNode;
  labelledBy?: string;
}) {
  return (
    <div className="fixed inset-0 z-[70] bg-slate-950/50 backdrop-blur-[2px] flex items-center justify-center p-4">
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby={labelledBy}
        className="w-full max-w-md rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden"
      >
        <div className="px-5 pt-5 pb-3 flex items-start gap-3">
          {icon && (
            <span className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 ${toneIconStyles[tone]}`}>
              {icon}
            </span>
          )}
          <h2 id={labelledBy} className="text-base font-black text-slate-900 leading-snug pt-1.5">
            {title}
          </h2>
        </div>
        <div className="px-5 pb-4 text-xs text-slate-700 leading-relaxed">{children}</div>
        {footer && <div className="px-5 py-3 bg-slate-50 border-t border-slate-200 flex justify-end gap-2">{footer}</div>}
      </div>
    </div>
  );
}

export function EmptyState({
  icon,
  title,
  body,
  actions,
  withMeowtor = false,
}: {
  icon?: ReactNode;
  title: string;
  body: ReactNode;
  actions?: ReactNode;
  withMeowtor?: boolean;
}) {
  return (
    <div className="rounded-2xl border-2 border-dashed border-slate-300 bg-white px-6 py-12 flex flex-col items-center text-center">
      {withMeowtor ? (
        <div className="w-24 h-24 rounded-2xl bg-[#FFFDF5] border border-amber-300 flex items-center justify-center mb-4 overflow-hidden">
          <Image src="/meowtor.svg" alt="" width={84} height={84} />
        </div>
      ) : (
        icon && (
          <div className="w-14 h-14 rounded-2xl bg-slate-100 border border-slate-200 text-slate-500 flex items-center justify-center mb-4">
            {icon}
          </div>
        )
      )}
      <h2 className="text-lg font-black text-slate-900">{title}</h2>
      <div className="text-sm text-slate-600 mt-1.5 max-w-md leading-relaxed">{body}</div>
      {actions && <div className="mt-5 flex flex-wrap justify-center gap-2">{actions}</div>}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Buttons & layout                                                    */
/* ------------------------------------------------------------------ */

export const btn = {
  primary:
    "inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600",
  secondary:
    "inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-white hover:bg-slate-100 text-slate-800 border border-slate-300 text-xs font-bold transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600",
  danger:
    "inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600",
  gold:
    "inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-amber-400 hover:bg-amber-300 text-slate-950 border border-amber-500 text-xs font-black transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600",
  disabled:
    "inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-slate-200 text-slate-500 text-xs font-bold cursor-not-allowed",
};

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs ${className}`}>{children}</section>;
}

export function CardTitle({ icon, children, right }: { icon?: ReactNode; children: ReactNode; right?: ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-3 pb-3 mb-4 border-b border-slate-100">
      <div className="flex items-center gap-2 min-w-0">
        {icon && <span className="text-amber-600 flex-shrink-0">{icon}</span>}
        <h2 className="text-sm font-extrabold text-slate-900 truncate">{children}</h2>
      </div>
      {right}
    </div>
  );
}

export function PageHeader({
  eyebrow,
  title,
  subtitle,
  right,
}: {
  eyebrow?: ReactNode;
  title: ReactNode;
  subtitle?: ReactNode;
  right?: ReactNode;
}) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 mb-6 border-b border-slate-200">
      <div>
        {eyebrow && <div className="text-[11px] font-bold uppercase tracking-wider text-amber-700 mb-1">{eyebrow}</div>}
        <h1 className="text-2xl font-black tracking-tight text-slate-900">{title}</h1>
        {subtitle && <p className="text-sm text-slate-600 mt-1 max-w-2xl">{subtitle}</p>}
      </div>
      {right && <div className="flex items-center gap-2 flex-wrap">{right}</div>}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Prototype-only state switcher (hidden in screenshots)               */
/* ------------------------------------------------------------------ */

export function StateSwitcher({ states, current }: { states: { id: string; label: string }[]; current: string }) {
  const pathname = usePathname();
  return (
    <nav
      data-proto-chrome
      aria-label="Prototype states"
      className="fixed bottom-6 left-6 z-[80] hidden md:flex flex-col gap-1 rounded-xl bg-slate-900/95 text-white p-2 shadow-xl max-w-[220px]"
    >
      <span className="px-2 pt-1 pb-1.5 text-[10px] font-bold uppercase tracking-wider text-slate-400">Prototype states</span>
      {states.map((s) => (
        <Link
          key={s.id}
          href={s.id === states[0].id ? pathname : `${pathname}?state=${s.id}`}
          className={`px-2 py-1 rounded-md text-[11px] font-semibold ${
            current === s.id ? "bg-amber-400 text-slate-950" : "text-slate-200 hover:bg-slate-800"
          }`}
        >
          {s.label}
        </Link>
      ))}
    </nav>
  );
}

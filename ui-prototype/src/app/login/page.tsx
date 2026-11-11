"use client";

import Image from "next/image";
import Link from "next/link";
import { Danger, Lock, ShieldTick, Verify, Notes, Flash, Refresh, Sms } from "reicon-react";
import { Banner, StateSwitcher, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

const STATES = ["main", "oauth-failed", "suspended"] as const;

function GoogleMark() {
  return (
    <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden>
      <path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z" />
      <path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z" />
      <path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z" />
      <path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z" />
    </svg>
  );
}

export default function LoginPage() {
  const state = useUiState(STATES, "main");

  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-white">
      {/* Brand panel */}
      <section className="hidden lg:flex flex-col justify-between bg-slate-900 text-white p-12 relative overflow-hidden">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-lg overflow-hidden border border-amber-400 bg-amber-50">
            <Image src="/meowtor-avatar.svg" alt="" width={36} height={36} />
          </div>
          <span className="font-black text-xl tracking-tight">Mentora</span>
        </div>

        <div className="max-w-md">
          <h1 className="text-4xl font-black tracking-tight leading-tight">
            Learn with a peer who&apos;s <span className="text-amber-400">already aced it.</span>
          </h1>
          <p className="mt-4 text-slate-300 text-sm leading-relaxed">
            Verified peer mentors, private two-person study rooms, and Meowtor, a study booster that asks the right
            questions instead of handing you answers.
          </p>
          <ul className="mt-8 space-y-3 text-sm">
            <li className="flex items-center gap-3">
              <span className="w-8 h-8 rounded-lg bg-emerald-500/15 text-emerald-300 flex items-center justify-center"><Verify size={16} weight="Filled" /></span>
              Every mentor badge is checked by an admin
            </li>
            <li className="flex items-center gap-3">
              <span className="w-8 h-8 rounded-lg bg-sky-500/15 text-sky-300 flex items-center justify-center"><Notes size={16} /></span>
              Shared notes + whiteboard, zero audio/video recording
            </li>
            <li className="flex items-center gap-3">
              <span className="w-8 h-8 rounded-lg bg-amber-500/15 text-amber-300 flex items-center justify-center"><Flash size={16} weight="Filled" /></span>
              Flashcards and a 3-day plan after every session
            </li>
          </ul>
        </div>

        <Image src="/meowtor.svg" alt="" width={260} height={260} className="absolute -right-10 bottom-10 opacity-90" />
        <p className="text-xs text-slate-500">© 2026 Mentora · CSC13002 Group 09</p>
      </section>

      {/* Auth panel */}
      <section className="flex items-center justify-center px-6 py-12 bg-slate-50 lg:bg-white">
        <div className="w-full max-w-sm">
          <div className="lg:hidden flex flex-col items-center mb-8">
            <div className="w-20 h-20 rounded-2xl bg-[#FFFDF5] border border-amber-300 flex items-center justify-center overflow-hidden">
              <Image src="/meowtor.svg" alt="" width={72} height={72} />
            </div>
            <span className="mt-3 font-black text-2xl tracking-tight text-slate-900">Mentora</span>
            <span className="text-xs text-slate-500">Peer mentorship for cấp 3 &amp; university</span>
          </div>

          {state === "suspended" ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm text-center">
              <div className="mx-auto w-14 h-14 rounded-2xl bg-slate-100 border border-slate-300 text-slate-600 flex items-center justify-center">
                <Lock size={26} weight="Filled" />
              </div>
              <h2 className="mt-4 text-xl font-black text-slate-900">Account under review</h2>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">
                <strong className="text-slate-900">minhtran2009@gmail.com</strong> has been temporarily suspended by a
                Mentora administrator while a community report is reviewed. You can&apos;t sign in until the review is
                complete.
              </p>
              <dl className="mt-5 text-left text-xs rounded-xl bg-slate-50 border border-slate-200 divide-y divide-slate-200">
                <div className="flex justify-between px-3 py-2"><dt className="text-slate-500">Status</dt><dd className="font-bold text-slate-900">Suspended · under review</dd></div>
                <div className="flex justify-between px-3 py-2"><dt className="text-slate-500">Since</dt><dd className="font-bold text-slate-900">Nov 09, 2026</dd></div>
                <div className="flex justify-between px-3 py-2"><dt className="text-slate-500">Typical review time</dt><dd className="font-bold text-slate-900">&lt; 48 hours</dd></div>
              </dl>
              <div className="mt-5 flex flex-col gap-2">
                <a href="mailto:support@mentora.app" className={btn.primary}><Sms size={14} /> Contact support</a>
                <Link href="/login" className={btn.secondary}>Use a different account</Link>
              </div>
            </div>
          ) : (
            <div>
              <h2 className="text-2xl font-black tracking-tight text-slate-900">Welcome back</h2>
              <p className="mt-1 text-sm text-slate-600">Sign in to find a mentor or open your study room.</p>

              {state === "oauth-failed" && (
                <Banner
                  role="alert"
                  tone="danger"
                  className="mt-6"
                  icon={<Danger size={16} weight="Filled" />}
                  title="Sign-in failed, please try again"
                >
                  Google didn&apos;t confirm your sign-in (the window was closed or access was denied). Nothing was
                  saved. Error 400 · ref a7f3.
                </Banner>
              )}

              <button
                className={`mt-6 w-full flex items-center justify-center gap-3 px-4 py-3 rounded-xl border text-sm font-bold transition-colors cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 ${
                  state === "oauth-failed"
                    ? "bg-slate-900 border-slate-900 text-white hover:bg-slate-800"
                    : "bg-white border-slate-300 text-slate-900 hover:bg-slate-50 shadow-2xs"
                }`}
              >
                {state === "oauth-failed" ? <Refresh size={18} /> : <GoogleMark />}
                {state === "oauth-failed" ? "Try Google sign-in again" : "Sign in with Google"}
              </button>

              <p className="mt-3 text-xs text-slate-500 text-center">
                Any Google account works: personal or school-issued. No domain restrictions.
              </p>

              <div className="mt-8 rounded-xl bg-slate-50 border border-slate-200 p-4 flex items-start gap-3">
                <ShieldTick size={18} weight="Filled" className="text-emerald-600 flex-shrink-0 mt-0.5" />
                <p className="text-xs text-slate-600 leading-relaxed">
                  We only read your name, email and avatar. Your session is kept in a secure HTTP-only cookie; first-time
                  users pick a role and school level next.
                </p>
              </div>

              <p className="mt-8 text-[11px] text-slate-400 text-center">
                By continuing you agree to the Mentora Community Guidelines and Privacy Policy.
              </p>
            </div>
          )}
        </div>
      </section>

      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main · Sign in" },
          { id: "oauth-failed", label: "Alt 3b · OAuth failed" },
          { id: "suspended", label: "Alt 4a · Suspended" },
        ]}
      />
    </div>
  );
}

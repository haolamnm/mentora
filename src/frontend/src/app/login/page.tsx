import Image from "next/image";
import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { Danger, ShieldTick } from "reicon-react";
import { AuthFrame } from "@/components/Brand";
import DevLoginForm from "@/components/DevLoginForm";
import { getAuthConfig, getMe, homeFor } from "@/lib/auth";
import { safeNext } from "@/lib/routes";

export const metadata: Metadata = { title: "Sign in | Mentora" };

const ERRORS: Record<string, string> = {
  oauth_failed: "Sign-in failed, please try again.",
  oauth_unavailable: "Google sign-in isn't configured on this server yet.",
};

type Props = { searchParams: Promise<{ next?: string; error?: string }> };

export default async function LoginPage({ searchParams }: Props) {
  const { next: rawNext, error } = await searchParams;
  const next = safeNext(rawNext);

  // Already signed in (server-confirmed, so a stale cookie can't loop): skip the form.
  const me = await getMe();
  if (me.kind === "ok") {
    const { user } = me;
    redirect(user.status === "active" ? (safeNext(next, user.role) ?? homeFor(user)) : homeFor(user));
  }

  const config = await getAuthConfig();
  const googleHref = `/api/auth/google/start${next ? `?next=${encodeURIComponent(next)}` : ""}`;
  const errorMessage = error ? (ERRORS[error] ?? ERRORS.oauth_failed) : null;

  return (
    <AuthFrame>
      <div className="bg-white border border-slate-200 rounded-2xl shadow-2xs p-6 sm:p-8">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl border border-amber-300 bg-amber-50 overflow-hidden flex-shrink-0">
            <Image src="/meowtor.svg" alt="" width={64} height={64} priority />
          </div>
          <div>
            <h1 className="text-xl font-black tracking-tight">Welcome to Mentora</h1>
            <p className="text-sm text-slate-500">
              Peer mentorship for high-school and university learners.
            </p>
          </div>
        </div>

        {errorMessage && (
          <div
            role="alert"
            className="mt-6 flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2.5 text-sm font-semibold text-red-700"
          >
            <Danger size={18} className="mt-0.5 flex-shrink-0" />
            <span>{errorMessage}</span>
          </div>
        )}

        <div className="mt-6">
          {config.google_enabled ? (
            <a
              href={googleHref}
              className="w-full flex items-center justify-center gap-3 py-2.5 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 text-sm font-bold text-slate-800 shadow-2xs transition-colors"
            >
              <GoogleMark />
              Sign in with Google
            </a>
          ) : (
            <button
              type="button"
              disabled
              title="Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET on the API to enable"
              className="w-full flex items-center justify-center gap-3 py-2.5 rounded-xl border border-slate-200 bg-slate-100 text-sm font-bold text-slate-400 cursor-not-allowed"
            >
              <GoogleMark />
              Sign in with Google (not configured)
            </button>
          )}
          <p className="mt-3 flex items-center justify-center gap-1.5 text-xs text-slate-500">
            <ShieldTick size={14} className="text-emerald-600" />
            Any Google account works, personal or school-issued.
          </p>
        </div>

        {config.dev_login_enabled && <DevLoginForm next={next} />}
      </div>
    </AuthFrame>
  );
}

function GoogleMark() {
  return (
    <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
      <path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z" />
      <path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z" />
      <path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z" />
      <path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z" />
    </svg>
  );
}

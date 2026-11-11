// Server-side Data Access Layer for auth. Import only from Server Components.
//
// The browser's HttpOnly session cookie is forwarded to FastAPI's
// /api/auth/me on every protected render. Authorization decisions are made by
// the backend (fresh DB role/status), never by decoding the JWT here.

import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { loginUrl, roleHome, SESSION_COOKIE, type Role } from "@/lib/routes";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";

export type SessionUser = {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  status: "pending" | "active";
  school_level: "high_school" | "university" | null;
  display_name: string | null;
  avatar_url: string | null;
};

export type MeResult =
  | { kind: "ok"; user: SessionUser }
  | { kind: "anonymous" }
  | { kind: "suspended"; disputeUrl: string };

export type AuthConfig = {
  google_enabled: boolean;
  dev_login_enabled: boolean;
  dispute_url: string;
};

async function sessionCookieHeader(): Promise<string | null> {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  return token ? `${SESSION_COOKIE}=${token}` : null;
}

/** GET a backend path with the caller's session cookie. */
export async function backendFetch(path: string): Promise<Response> {
  const cookie = await sessionCookieHeader();
  return fetch(`${BACKEND_URL}${path}`, {
    headers: cookie ? { cookie } : {},
    cache: "no-store",
  });
}

export async function getMe(): Promise<MeResult> {
  if (!(await sessionCookieHeader())) return { kind: "anonymous" };
  const res = await backendFetch("/api/auth/me");
  if (res.ok) return { kind: "ok", user: (await res.json()) as SessionUser };
  if (res.status === 403) {
    const body = (await res.json().catch(() => ({}))) as { code?: string; dispute_url?: string };
    if (body.code === "account_suspended") {
      return { kind: "suspended", disputeUrl: body.dispute_url ?? "" };
    }
  }
  if (res.status >= 500) throw new Error(`Auth service error (${res.status})`);
  return { kind: "anonymous" };
}

export async function getAuthConfig(): Promise<AuthConfig> {
  try {
    const res = await fetch(`${BACKEND_URL}/api/auth/config`, { cache: "no-store" });
    if (res.ok) return (await res.json()) as AuthConfig;
  } catch {
    // fall through to safe defaults
  }
  return { google_enabled: false, dev_login_enabled: false, dispute_url: "" };
}

/**
 * Guard for role areas. Redirects: signed out -> /login?next, suspended ->
 * /suspended, pending -> /onboarding, wrong role -> /forbidden.
 */
export async function requireRole(role: Role, currentPath: string): Promise<SessionUser> {
  const me = await getMe();
  if (me.kind === "suspended") redirect("/suspended");
  if (me.kind === "anonymous") redirect(loginUrl(currentPath));
  const { user } = me;
  if (user.status === "pending") redirect(`/onboarding?next=${encodeURIComponent(currentPath)}`);
  if (user.role !== role) redirect("/forbidden");
  return user;
}

export function homeFor(user: SessionUser): string {
  return user.status === "pending" ? "/onboarding" : roleHome(user.role);
}

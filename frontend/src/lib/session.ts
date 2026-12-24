/**
 * Session and onboarding client (S4-03 / SCRUM-55).
 *
 * Works against two backends:
 *  - today: PA3 demo auth (`/api/demo/*`, `/api/me`, `/api/logout`) when MENTORA_DEMO_AUTH=1;
 *  - S4-05 (Minh): Google sign-in + onboarding, using the endpoint shapes proposed in
 *    specs/009-connected-discovery-auth-ui/contracts/auth-ui.md.
 * Missing S4-05 endpoints (404) are reported as "not available yet", never faked.
 */
import { ApiError, api } from "./api";
import { getSupabase } from "./supabase";

export type Role = "learner" | "mentor" | "admin";
export type SelfServiceRole = Exclude<Role, "admin">;
export type SchoolLevel = "high_school" | "university";

export type SessionUser = {
  id: string;
  name: string;
  role: Role;
  /** Absent on PA3 demo accounts, which are treated as already onboarded. */
  status?: "pending" | "active" | "suspended";
  school_level?: SchoolLevel | null;
  email?: string | null;
};

export type AuthConfig = {
  google_enabled: boolean;
  demo_enabled: boolean;
  dispute_url: string | null;
  /** True only when the Supabase project has the Google provider enabled. */
  supabase_google_enabled?: boolean;
  /** False when the backend has no /api/auth/config yet (S4-05 not merged). */
  auth_service: boolean;
};

export type DemoAccount = { id: string; name: string; role: Role };

export type OnboardingInput = {
  role: SelfServiceRole;
  /** Optional: the server accepts null for people who are not in school. */
  school_level: SchoolLevel | null;
  display_name: string;
  next?: string;
  /** Google sign-up ticket from the callback; absent for a pending session. */
  ticket?: string;
};

export type MentorProfileInput = {
  bio: string;
  courses: string[];
  subjects: string[];
  school_level: string;
  published: boolean;
  headline?: string;
  experience?: string;
  languages?: string[];
  teaching_scope?: string[];
  out_of_scope?: string[];
};

const ROLE_HOME: Record<Role, string> = { learner: "/discover", mentor: "/booking", admin: "/admin" };

/** Only same-site absolute paths are allowed as return targets (no open redirects). */
export function safeNext(value: string | null | undefined, fallback = "/discover"): string {
  // Browsers drop control characters from addresses, so "/<tab>/evil.example" means "//evil.example".
  if (!value || !/^\/(?![/\\])[^\p{Cc}]*$/u.test(value)) return fallback;
  if (value.startsWith("/login") || value.startsWith("/onboarding") || value.startsWith("/api/")) return fallback;
  return value;
}

export function homeFor(user: SessionUser): string {
  return ROLE_HOME[user.role] ?? "/discover";
}

export function needsOnboarding(user: SessionUser): boolean {
  return user.status === "pending";
}

export function loginHref(next: string, reason?: "expired" | "signin"): string {
  const params = new URLSearchParams({ next: safeNext(next) });
  if (reason) params.set("reason", reason);
  return `/login?${params}`;
}

export function isExpired(error: unknown): boolean {
  return error instanceof ApiError && error.status === 401 &&
    (error.code === "session_expired" || /expired/i.test(error.message));
}

export function isUnauthenticated(error: unknown): boolean {
  return error instanceof ApiError && error.status === 401;
}

/** Current user, or null (with `expired`) when signed out. Network/server failures propagate. */
export async function loadSession(): Promise<{ user: SessionUser | null; expired: boolean }> {
  try {
    return { user: await api<SessionUser>("/me"), expired: false };
  } catch (error) {
    // The API client is already moving a suspended account to the sign-in page.
    if (error instanceof ApiError && error.code === "suspended") return { user: null, expired: false };
    if (isUnauthenticated(error)) return { user: null, expired: isExpired(error) };
    throw error;
  }
}

export async function getSession(): Promise<SessionUser | null> {
  return (await loadSession()).user;
}

export async function getAuthConfig(): Promise<AuthConfig> {
  try {
    const config = await api<Omit<AuthConfig, "auth_service">>("/auth/config");
    return { ...config, auth_service: true };
  } catch (error) {
    if (!(error instanceof ApiError) || error.status !== 404) throw error;
    // S4-05 not deployed: fall back to the PA3 demo switch only.
    const demo = await getDemoAccounts();
    return { google_enabled: false, demo_enabled: demo.length > 0, dispute_url: null, supabase_google_enabled: false, auth_service: false };
  }
}

export async function getDemoAccounts(): Promise<DemoAccount[]> {
  try {
    return await api<DemoAccount[]>("/demo/accounts");
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return [];
    throw error;
  }
}

export function googleStartHref(next: string): string {
  return `/api/auth/google/start?${new URLSearchParams({ next: safeNext(next) })}`;
}

export async function demoLogin(id: string): Promise<SessionUser> {
  await api("/demo/login", "POST", { user_id: id });
  announceSessionChange();
  return api<SessionUser>("/me");
}

export async function signOut(): Promise<void> {
  const supabase = getSupabase();
  if (supabase) await supabase.auth.signOut();
  await api("/logout", "POST", {});
}

export async function completeOnboarding(input: OnboardingInput): Promise<{ user: SessionUser; redirect_to: string }> {
  try {
    const result = await api<SessionUser | { user: SessionUser; redirect_to?: string }>("/auth/onboarding", "POST", input);
    if ("user" in result) {
      return { user: result.user, redirect_to: result.redirect_to ?? input.next ?? homeFor(result.user) };
    }
    return { user: result, redirect_to: input.next ?? homeFor(result) };
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      throw new ApiError("Account onboarding is not available on this server yet (pending the authentication service, S4-05).", 404, "onboarding_unavailable");
    }
    throw error;
  }
}

export async function saveMentorProfile(input: MentorProfileInput) {
  return api("/mentors/me/profile", "PUT", input);
}

/** Splits a comma/newline separated tag field into trimmed, de-duplicated tags. */
export function parseTags(value: string): string[] {
  return [...new Set(value.split(/[,\n]/).map(tag => tag.trim()).filter(Boolean))];
}

/** Messages for the `?error=` codes the Google callback redirects with. */
export const LOGIN_ERRORS: Record<string, string> = {
  access_denied: "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready.",
  oauth_failed: "Google sign-in could not be completed. Please try again.",
  oauth_unavailable: "Google sign-in is not configured on this server yet.",
  suspended: "This account is suspended. Contact the Mentora team if you think this is a mistake.",
  // Codes the API's Google callback redirects with (features/auth/service.py, provider.py).
  invalid_state: "This sign-in attempt expired or was already used. Start again.",
  account_exists: "This email already has an account. Sign in with the Google account you used before.",
  email_not_verified: "Your Google email is not verified. Verify it with Google, then try again.",
  provider_unavailable: "Google sign-in is not responding right now. Try again in a minute.",
  provider_not_configured: "Google sign-in is not configured on this server yet.",
  invalid_provider_response: "Google sent an unexpected answer. Try again.",
  sign_in_failed: "Google sign-in could not be completed. Please try again.",
  ticket_invalid: "This sign-up expired or was already used. Sign in again.",
};

/** Lets the shared navbar refresh after a screen changes the signed-in account. */
export const SESSION_EVENT = "mentora:session";
export function announceSessionChange() {
  window.dispatchEvent(new Event(SESSION_EVENT));
}

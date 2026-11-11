// Shared (client + server) routing helpers. Mirrors app/security.py safe_next().

export type Role = "mentee" | "mentor" | "admin";

export const SESSION_COOKIE = "mentora_session";

export const ROLE_HOME: Record<Role, string> = {
  mentee: "/mentee",
  mentor: "/mentor",
  admin: "/admin",
};

const ROLE_AREAS = Object.values(ROLE_HOME);
const AUTH_PAGES = ["/login", "/onboarding", "/suspended", "/forbidden"];

export function roleHome(role: string): string {
  return ROLE_HOME[role as Role] ?? "/";
}

/** Same-origin relative path safe to redirect to (optionally for a given role), else null. */
export function safeNext(next: string | null | undefined, role?: string): string | null {
  if (!next || next.length > 512) return null;
  if (!next.startsWith("/") || next.startsWith("//")) return null;
  if (/[\x00-\x1f\x7f\\]/.test(next)) return null;
  const path = next.split(/[?#]/, 1)[0];
  if (path === "/api" || path.startsWith("/api/")) return null;
  if (AUTH_PAGES.includes(path)) return null;
  if (role) {
    const own = roleHome(role);
    for (const area of ROLE_AREAS) {
      if ((path === area || path.startsWith(`${area}/`)) && area !== own) return null;
    }
  }
  return next;
}

export function loginUrl(next?: string | null): string {
  const safe = safeNext(next);
  return safe ? `/login?next=${encodeURIComponent(safe)}` : "/login";
}

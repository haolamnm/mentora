// Shared HTTP client for the Mentora API (Client–Server boundary).
// Next.js rewrites /api/* to the FastAPI server (see next.config.ts), so calls
// are same-origin and the HTTP-only session cookie is sent automatically.
// A Supabase Auth access token is attached when one exists; the backend verifies
// it and falls back to the legacy demo cookie otherwise.
import { getSupabase } from "./supabase";

/** Error carrying the HTTP status and optional machine-readable code, so screens can choose a recovery path. */
export class ApiError extends Error {
  constructor(message: string, readonly status: number, readonly code?: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function authHeaders(): Promise<Record<string, string>> {
  const supabase = getSupabase();
  let token: string | undefined;
  if (supabase) {
    try {
      token = (await supabase.auth.getSession()).data.session?.access_token;
    } catch {
      token = undefined;
    }
  }
  const headers: Record<string, string> = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

async function request<T>(
  path: string,
  method: string,
  headers: Record<string, string>,
  body?: BodyInit,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      method, credentials: "same-origin", cache: "no-store", headers,
      ...(body === undefined ? {} : { body }),
    });
  } catch {
    throw new ApiError("Cannot reach Mentora. Check your connection and try again.", 0, "network");
  }
  const data = await response.json().catch(() => null);
  // Suspension can happen mid-visit, on any screen, so it is handled once here.
  if (errorCode(data?.detail) === "suspended" && location.pathname !== "/login") location.replace("/login?error=suspended");
  if (!response.ok) throw new ApiError(errorMessage(data?.detail), response.status, errorCode(data?.detail));
  return data as T;
}

export async function api<T>(path: string, method = "GET", body?: unknown, extraHeaders?: Record<string, string>): Promise<T> {
  const headers = { ...extraHeaders, ...await authHeaders() };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  return request<T>(path, method, headers, body === undefined ? undefined : JSON.stringify(body));
}

/** Multipart upload for endpoints that take files (e.g. FG9 course resources). */
export async function apiUpload<T>(path: string, form: FormData, method = "POST"): Promise<T> {
  return request<T>(path, method, await authHeaders(), form);
}

// Backend errors are either a string, {code, message}, or a FastAPI 422 list.
function errorMessage(detail: unknown): string {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((item: { msg: string }) => item.msg).join(" ");
  if (detail && typeof detail === "object" && "message" in detail) return String(detail.message);
  return "Service unavailable. Please try again.";
}

function errorCode(detail: unknown): string | undefined {
  return detail && typeof detail === "object" && "code" in detail && typeof detail.code === "string" ? detail.code : undefined;
}

// Shared HTTP client for the Mentora API (Client–Server boundary).
// Next.js rewrites /api/* to the FastAPI server (see next.config.ts), so calls
// are same-origin and the HTTP-only session cookie is sent automatically.
// Feature modules (src/lib/<feature>-api.ts) hold types and call `api()`.

/** Error carrying the HTTP status and optional machine-readable code, so screens can choose a recovery path. */
export class ApiError extends Error {
  constructor(message: string, readonly status: number, readonly code?: string) {
    super(message);
    this.name = "ApiError";
  }
}

export async function api<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      method, credentials: "same-origin", cache: "no-store",
      ...(body === undefined ? {} : { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }),
    });
  } catch {
    throw new ApiError("Cannot reach Mentora. Check your connection and try again.", 0, "network");
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data?.detail), response.status, errorCode(data?.detail));
  return data as T;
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

"use client";

import { useSearchParams } from "next/navigation";

/**
 * Reads the `?state=` query param so every alternative flow of a use case
 * can be opened (and screenshotted) directly, e.g. `/login?state=oauth-failed`.
 * Unknown values fall back to the main-flow state.
 */
export function useUiState<T extends string>(allowed: readonly T[], fallback: T): T {
  const params = useSearchParams();
  const raw = params.get("state") ?? "";
  return (allowed as readonly string[]).includes(raw) ? (raw as T) : fallback;
}

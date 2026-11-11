"use client";

import { useRouter } from "next/navigation";
import { useCallback } from "react";

/**
 * Navigate after the session cookie changed (sign-in, onboarding, sign-out):
 * replace the history entry and refresh so Server Components re-run their
 * auth checks with the new cookie instead of reusing cached RSC payloads.
 */
export function useGo() {
  const router = useRouter();
  return useCallback(
    (href: string) => {
      router.replace(href);
      router.refresh();
    },
    [router],
  );
}

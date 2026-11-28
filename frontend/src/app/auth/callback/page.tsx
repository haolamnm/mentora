"use client";

/**
 * Supabase Auth callback (PKCE). Exchanges the code, then decides whether the
 * person needs app onboarding or can continue to the requested screen.
 */
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import styles from "@/components/auth/auth.module.css";
import { grotesk } from "@/lib/fonts";
import { api } from "@/lib/api";
import {
  homeFor, needsOnboarding, safeNext, type SessionUser,
} from "@/lib/session";
import { getSupabase } from "@/lib/supabase";

export default function AuthCallbackPage() {
  const router = useRouter();
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    (async () => {
      const params = new URLSearchParams(location.search);
      const target = safeNext(params.get("next"));
      const code = params.get("code");
      const denied = params.get("error") ?? new URLSearchParams(location.hash.slice(1)).get("error");
      if (denied) {
        router.replace(`/login?error=${denied === "access_denied" ? "access_denied" : "oauth_failed"}`);
        return;
      }
      const supabase = getSupabase();
      if (!supabase) {
        router.replace("/login?error=oauth_failed");
        return;
      }
      try {
        let { data } = await supabase.auth.getSession();
        if (!data.session && code) {
          const exchanged = await supabase.auth.exchangeCodeForSession(code);
          if (exchanged.error) throw exchanged.error;
          data = exchanged.data;
        }
        if (!data.session) {
          router.replace("/login?error=oauth_failed");
          return;
        }
        const me = await api<SessionUser>("/me");
        if (!alive) return;
        if (needsOnboarding(me)) {
          router.replace(`/onboarding?${new URLSearchParams({ next: target })}`);
          return;
        }
        router.replace(safeNext(target, homeFor(me)));
      } catch (reason) {
        if (alive) {
          setError((reason as Error).message);
          router.replace("/login?error=oauth_failed");
        }
      }
    })();
    return () => { alive = false; };
  }, [router]);

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.card}>
        <h1>Finishing sign-in…</h1>
        <p className={styles.muted} aria-busy={!error}>
          {error || "Checking your Google account with Supabase Auth."}
        </p>
      </div>
    </div>
  );
}

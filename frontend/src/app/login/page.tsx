"use client";

/**
 * UC-01 Sign in (S4-03, SCRUM-55).
 * Google sign-in is offered only when the server reports it is configured (S4-05).
 * PA3 synthetic demo accounts are listed only when the server runs in explicit demo mode.
 */
import Image from "next/image";
import { useRouter } from "next/navigation";
import MeowtorScene from "@/components/auth/MeowtorScene";
import { useCallback, useEffect, useState } from "react";
import styles from "@/components/auth/auth.module.css";
import { grotesk } from "@/lib/fonts";
import {
  LOGIN_ERRORS, demoLogin, getAuthConfig, getDemoAccounts, homeFor, loadSession,
  needsOnboarding, safeNext, type AuthConfig, type DemoAccount, type SessionUser,
} from "@/lib/session";
import { getSupabase } from "@/lib/supabase";

const DESTINATIONS: Record<string, string> = { "/discover": "mentor search", "/booking": "your sessions", "/learn": "the study room" };

export default function LoginPage() {
  const router = useRouter();
  const [next, setNext] = useState("/discover");
  const [config, setConfig] = useState<AuthConfig | null>(null);
  const [accounts, setAccounts] = useState<DemoAccount[]>([]);
  const [callbackError, setCallbackError] = useState("");
  const [expired, setExpired] = useState(false);
  const [loadError, setLoadError] = useState("");
  const [actionError, setActionError] = useState("");
  const [pending, setPending] = useState<string | null>(null);

  const proceed = useCallback((user: SessionUser, target: string) => {
    if (needsOnboarding(user)) router.replace(`/onboarding?${new URLSearchParams({ next: target })}`);
    // Mentor search is no use to an administrator who asked for no particular page.
    else if (user.role === "admin" && !new URLSearchParams(location.search).get("next")) router.replace(homeFor(user));
    else router.replace(safeNext(target, homeFor(user)));
  }, [router]);

  const load = useCallback(async () => {
    const params = new URLSearchParams(location.search);
    const target = safeNext(params.get("next"));
    const code = params.get("error");
    const ticket = params.get("ticket");
    if (ticket) {
      router.replace(`/onboarding?${new URLSearchParams({ ticket, next: target })}`);
      return;
    }
    try {
      const session = await loadSession();
      setNext(target);
      setCallbackError(code ? LOGIN_ERRORS[code] ?? LOGIN_ERRORS.oauth_failed : "");
      setExpired(params.get("reason") === "expired");
      if (session.user && !code) { proceed(session.user, target); return; }
      const nextConfig = await getAuthConfig();
      setAccounts(nextConfig.demo_enabled ? await getDemoAccounts() : []);
      setConfig(nextConfig);
    } catch (error) {
      setNext(target);
      setLoadError((error as Error).message);
    }
  }, [proceed, router]);

  useEffect(() => {
    // Defer to a microtask so state updates happen after the session request, not during the effect.
    void Promise.resolve().then(load);
  }, [load]);

  function retry() {
    setLoadError(""); setConfig(null);
    void load();
  }

  async function chooseDemo(account: DemoAccount) {
    setPending(account.id); setActionError("");
    try {
      proceed(await demoLogin(account.id), next);
    } catch (error) {
      setActionError((error as Error).message);
      setPending(null);
    }
  }

  async function chooseGoogle() {
    const supabase = getSupabase();
    const fallback = () => {
      // API redirect (not a Next.js page): a full navigation is required.
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.assign(`/api/auth/google/start?next=${encodeURIComponent(next)}`);
    };
    if (!supabase || config?.supabase_google_enabled !== true) {
      fallback();
      return;
    }
    setPending("google"); setActionError("");
    const { error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: `${location.origin}/auth/callback?next=${encodeURIComponent(next)}`,
      },
    });
    if (error) {
      // Until the Supabase project enables the Google provider, keep the
      // backend-owned OAuth flow available as a migration fallback.
      if (/provider.*not enabled|not enabled/i.test(error.message)) {
        fallback();
        return;
      }
      setActionError(error.message);
      setPending(null);
    }
  }

  const noMethod = config && !config.google_enabled && accounts.length === 0;

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.grid}>
        <section>
          <h1>Say what you&rsquo;re stuck on. Meet someone who&rsquo;s been there.</h1>
          <p className={styles.lead}>Describe what you need in your own words. Mentora finds a peer who has learned it, shows how their grades were checked, and gives you a quiet room to study together.</p>
          <MeowtorScene />
        </section>

        <section className={styles.card} aria-labelledby="signin-title">
          <div className={styles.signinHead}>
            <Image src="/meowtor-avatar.svg" alt="" width={44} height={44} />
            <h2 id="signin-title">Sign in to Mentora</h2>
          </div>
          <p className={styles.cardIntro}>{DESTINATIONS[next.split("?")[0]] ? `After signing in you will go to ${DESTINATIONS[next.split("?")[0]]}.` : "After signing in you will go back to the page you opened."}</p>

          <div aria-live="polite">
            {expired && !callbackError && <p role="status" className={styles.info}>Your session expired. Sign in again to continue where you left off.</p>}
            {callbackError && (
              <p role="alert" className={styles.alert} data-testid="login-error">
                {callbackError}
                {config?.dispute_url && callbackError === LOGIN_ERRORS.suspended && <> <a href={config.dispute_url}>Contact us</a>.</>}
              </p>
            )}
            {actionError && <p role="alert" className={styles.alert}>{actionError}</p>}
          </div>

          {loadError ? (
            <div role="alert" className={styles.alert}>
              <p style={{ margin: "0 0 10px" }}>{loadError}</p>
              <button onClick={retry}>Try again</button>
            </div>
          ) : !config ? (
            <p className={styles.muted} aria-busy="true">Checking sign-in options…</p>
          ) : (
            <div className={styles.stackList}>
              {config.google_enabled ? (
                <button
                  type="button"
                  className={`${styles.button} ${styles.primary}`}
                  onClick={() => void chooseGoogle()}
                  disabled={!!pending}
                >
                  {pending === "google" ? "Opening Google…" : "Continue with Google"}
                </button>
              ) : (
                <p className={styles.info} data-testid="google-unavailable">
                  Google sign-in is not set up on this server yet.{config.auth_service ? "" : " It arrives with the authentication service (S4-05)."}
                </p>
              )}

              {accounts.length > 0 && (
                <>
                  <div className={styles.divider}>or use a demo account</div>
                  <div className={styles.accounts} role="group" aria-label="Local demo accounts">
                    {accounts.map(account => (
                      <button key={account.id} disabled={!!pending} onClick={() => void chooseDemo(account)}>
                        <span>{pending === account.id ? "Signing in…" : account.name}</span>
                        <small>{account.role}</small>
                      </button>
                    ))}
                  </div>
                  <p className={styles.muted}>Demo accounts hold made-up data for local testing. They are not Google accounts. Administrator access is only granted by the Mentora team.</p>
                </>
              )}

              {noMethod && <p className={styles.alert}>No sign-in method is enabled on this server. Ask the team to configure Google sign-in.</p>}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

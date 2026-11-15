"use client";

/**
 * UC-01 Sign in (S4-03, SCRUM-55).
 * Google sign-in is offered only when the server reports it is configured (S4-05).
 * PA3 synthetic demo accounts are listed only when the server runs in explicit demo mode.
 */
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import styles from "@/components/auth/auth.module.css";
import {
  LOGIN_ERRORS, demoLogin, getAuthConfig, getDemoAccounts, googleStartHref, homeFor, loadSession,
  needsOnboarding, safeNext, type AuthConfig, type DemoAccount, type SessionUser,
} from "@/lib/session";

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
    else router.replace(safeNext(target, homeFor(user)));
  }, [router]);

  const load = useCallback(async () => {
    const params = new URLSearchParams(location.search);
    const target = safeNext(params.get("next"));
    const code = params.get("error");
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
  }, [proceed]);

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

  const noMethod = config && !config.google_enabled && accounts.length === 0;

  return (
    <div className={styles.page}>
      <div className={styles.grid}>
        <section>
          <p className={styles.eyebrow}>Mentora / Sign in</p>
          <h1>Learn with a peer <em>who just aced it.</em></h1>
          <p className={styles.lead}>Sign in to find mentors, book sessions and keep your study notes. Any Google account works — no school email needed.</p>
          <p className={styles.muted}>Administrator access is granted by the Mentora team. It can never be chosen during sign-up.</p>
        </section>

        <section className={styles.card} aria-labelledby="signin-title">
          <h2 id="signin-title">Sign in</h2>
          <p className={styles.muted}>You will return to <code>{next}</code> afterwards.</p>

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
            <div className={styles.stack}>
              {config.google_enabled ? (
                <a className={`${styles.button} ${styles.primary}`} href={googleStartHref(next)} aria-disabled={!!pending}>
                  Continue with Google
                </a>
              ) : (
                <p className={styles.info} data-testid="google-unavailable">
                  Google sign-in is not available on this server yet{config.auth_service ? "." : " — it arrives with the authentication service (S4-05)."}
                </p>
              )}

              {accounts.length > 0 && (
                <>
                  <div className={styles.divider}>or use a local demo account</div>
                  <div className={styles.accounts} role="group" aria-label="Local demo accounts">
                    {accounts.map(account => (
                      <button key={account.id} disabled={!!pending} onClick={() => void chooseDemo(account)}>
                        <span>{pending === account.id ? "Signing in…" : account.name}</span>
                        <small>{account.role}</small>
                      </button>
                    ))}
                  </div>
                  <p className={styles.muted}>Synthetic accounts for local rehearsal only. They are not Google accounts.</p>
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

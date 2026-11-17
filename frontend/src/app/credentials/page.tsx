"use client";

/**
 * Mentor credential submission (SCRUM-111 / UC-10).
 * The browser never decides the outcome: it submits evidence and renders whatever
 * status the server returns. Non-mentors get a safe panel and no API call.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useState } from "react";
import StatusBadge from "@/components/credentials/StatusBadge";
import {
  CREDENTIAL_KINDS,
  kindLabel,
  listMyCredentials,
  submitCredential,
  type CredentialKind,
  type CredentialList,
} from "@/lib/credentials-api";
import {
  isUnauthenticated,
  loadSession,
  loginHref,
  type SessionUser,
} from "@/lib/session";

const KIND_OPTIONS = CREDENTIAL_KINDS;

const stamp = (iso: string) =>
  new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Ho_Chi_Minh",
  }).format(new Date(iso));

export default function CredentialsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [ready, setReady] = useState(false);
  const [data, setData] = useState<CredentialList | null>(null);
  const [kind, setKind] = useState<CredentialKind>("degree");
  const [evidence, setEvidence] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    try {
      setData(await listMyCredentials());
      setError("");
    } catch (problem) {
      setError((problem as Error).message);
    }
  }, []);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(
            loginHref("/credentials", session.expired ? "expired" : "signin"),
          );
          return;
        }
        setUser(session.user);
        if (session.user.role === "mentor") await load();
      } catch (problem) {
        if (alive) setError((problem as Error).message);
      } finally {
        if (alive) setReady(true);
      }
    })();
    return () => {
      alive = false;
    };
  }, [load, router]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setFormError("");
    setNotice("");
    const trimmed = evidence.trim();
    if (trimmed.length < 3 || trimmed.length > 2000) {
      setFormError("Evidence must be between 3 and 2000 characters.");
      return;
    }
    setSaving(true);
    try {
      await submitCredential(kind, trimmed);
      setEvidence("");
      setNotice("Submitted. An administrator will review this claim.");
      await load();
    } catch (problem) {
      setFormError((problem as Error).message);
      if (isUnauthenticated(problem)) {
        router.replace(loginHref("/credentials", "expired"));
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl">
        <header className="mb-8 flex flex-wrap items-end justify-between gap-3 border-b border-slate-200 pb-4">
          <div>
            <p className="text-[11px] font-semibold tracking-[0.16em] text-slate-500 uppercase">
              Mentor account
            </p>
            <h1 className="mt-1 text-2xl font-bold tracking-tight">Credentials</h1>
            <p className="mt-1 text-sm text-slate-600">
              Submit evidence for a degree, certificate, license or work
              experience. Only an administrator can approve or reject a claim.
            </p>
          </div>
          <Link
            href="/booking"
            className="rounded border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
          >
            Back to sessions
          </Link>
        </header>

        {!ready ? (
          <p className="text-sm text-slate-500" aria-busy="true">
            Checking your account…
          </p>
        ) : !user ? (
          <p className="text-sm text-slate-500">Taking you to sign in…</p>
        ) : user.role !== "mentor" ? (
          <section
            role="status"
            data-testid="credentials-unavailable"
            className="rounded-xl border border-slate-200 bg-white p-6"
          >
            <h2 className="text-base font-semibold">
              Credential submission is for mentors
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Your account is signed in as a {user.role}. Learners can review a
              mentor&apos;s public badge on their profile, but cannot submit
              evidence here.
            </p>
            <Link
              href="/discover"
              className="mt-4 inline-block rounded bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-700"
            >
              Back to mentor search
            </Link>
          </section>
        ) : (
          <div className="space-y-8">
            <section className="rounded-xl border border-slate-200 bg-white p-6">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-base font-semibold">Your review status</h2>
                {data && <StatusBadge status={data.credential_status} />}
              </div>
              <p className="mt-2 text-sm text-slate-600">
                A rejected kind may be submitted again with clearer evidence. A
                second claim of the same kind stays blocked while one is pending.
              </p>
            </section>

            <section className="rounded-xl border border-slate-200 bg-white p-6">
              <h2 className="text-base font-semibold">Your claims</h2>
              {error && (
                <div
                  role="alert"
                  className="mt-3 rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800"
                >
                  {error}
                </div>
              )}
              {!data ? (
                <p className="mt-3 text-sm text-slate-500" aria-busy="true">
                  Loading claims…
                </p>
              ) : data.items.length === 0 ? (
                <p className="mt-3 text-sm text-slate-500" data-testid="credentials-empty">
                  No claims yet. Submit your first piece of evidence below.
                </p>
              ) : (
                <ul className="mt-4 space-y-3" data-testid="credentials-list">
                  {data.items.map(item => (
                    <li
                      key={item.id}
                      data-testid="credential-item"
                      className="rounded-lg border border-slate-200 p-4"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <h3 className="text-sm font-semibold">
                          {kindLabel(item.kind)}
                        </h3>
                        <StatusBadge status={item.status} />
                      </div>
                      <p className="mt-2 text-sm whitespace-pre-wrap text-slate-700">
                        {item.evidence}
                      </p>
                      <p className="mt-2 text-xs text-slate-500">
                        Submitted {stamp(item.submitted_at)}
                      </p>
                      {item.decision_reason && (
                        <p
                          className="mt-2 rounded bg-slate-50 px-3 py-2 text-xs text-slate-700"
                          data-testid="credential-decision-reason"
                        >
                          Reviewer: {item.decision_reason}
                        </p>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="rounded-xl border border-slate-200 bg-white p-6">
              <h2 className="text-base font-semibold">Submit evidence</h2>
              <form className="mt-4 space-y-4" onSubmit={submit} data-testid="credential-form">
                <div>
                  <label htmlFor="credential-kind" className="text-xs font-semibold text-slate-700">
                    Claim type
                  </label>
                  <select
                    id="credential-kind"
                    value={kind}
                    onChange={event => setKind(event.target.value as CredentialKind)}
                    className="mt-1 w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm"
                  >
                    {KIND_OPTIONS.map(option => (
                      <option key={option.value} value={option.value}>
                        {option.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="credential-evidence" className="text-xs font-semibold text-slate-700">
                    Evidence
                  </label>
                  <textarea
                    id="credential-evidence"
                    rows={5}
                    maxLength={2000}
                    value={evidence}
                    onChange={event => setEvidence(event.target.value)}
                    placeholder="Describe the document or experience an administrator can check."
                    className="mt-1 w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm"
                  />
                  <p className="mt-1 text-xs text-slate-500">
                    {evidence.trim().length}/2000 characters. At least 3.
                  </p>
                </div>
                {formError && (
                  <p role="alert" className="text-sm text-rose-700">
                    {formError}
                  </p>
                )}
                {notice && (
                  <p role="status" className="text-sm text-emerald-800">
                    {notice}
                  </p>
                )}
                <button
                  type="submit"
                  data-testid="credential-submit"
                  disabled={saving}
                  className="rounded bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700 disabled:opacity-50"
                >
                  {saving ? "Submitting…" : "Submit for review"}
                </button>
              </form>
            </section>
          </div>
        )}
      </div>
    </main>
  );
}

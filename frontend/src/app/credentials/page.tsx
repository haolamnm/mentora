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
import StudySkeleton from "@/components/StudySkeleton";
import {
  CREDENTIAL_KINDS,
  kindLabel,
  listMyCredentials,
  submitCredential,
  type CredentialKind,
  type CredentialList,
} from "@/lib/credentials-api";
import { grotesk } from "@/lib/fonts";
import {
  isUnauthenticated,
  loadSession,
  loginHref,
  type SessionUser,
} from "@/lib/session";

const KIND_OPTIONS = CREDENTIAL_KINDS;

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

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
    if (trimmed.length < 3 || trimmed.length > 1000) {
      setFormError("Evidence must be between 3 and 1,000 characters.");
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
    <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip px-4 py-9 text-[#18223B] sm:px-8`}>
      <div className="mx-auto max-w-[1060px]">
        <header className="mb-7 flex flex-wrap items-end justify-between gap-4 border-b border-[#DCE2EE] pb-5">
          <div>
            <h1 className="text-3xl sm:text-4xl font-extrabold tracking-[-0.03em] leading-tight">
              Credentials
            </h1>
            <p className="mt-1.5 text-sm sm:text-[15px] text-[#5B6680] max-w-[60ch]">
              Submit evidence for a degree, certificate, license or work
              experience. Only an administrator can approve or reject a claim.
            </p>
          </div>
          <Link
            href="/booking"
            className={`rounded-[5px] border-[1.5px] border-[#18223B] bg-white px-3.5 py-2 text-sm font-bold text-[#18223B] transition-colors duration-150 hover:bg-[#EEF1F7] active:translate-y-px ${focus}`}
          >
            Back to sessions
          </Link>
        </header>

        {!ready ? (
          <StudySkeleton variant="split" rows={2} label="Checking your account…" />
        ) : !user ? (
          <p className="text-sm text-[#5B6680]">Taking you to sign in…</p>
        ) : user.role !== "mentor" ? (
          <section
            role="status"
            data-testid="credentials-unavailable"
            className="rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-6 shadow-[5px_5px_0_#2346D5] max-w-2xl"
          >
            <h2 className="text-lg font-extrabold tracking-[-0.015em]">
              Credential submission is for mentors
            </h2>
            <p className="mt-2 text-sm text-[#5B6680]">
              Your account is signed in as a {user.role}. Learners can review a
              mentor&apos;s public badge on their profile, but cannot submit
              evidence here.
            </p>
            <Link
              href="/discover"
              className={`mt-4 inline-block rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] px-4 py-2 text-sm font-bold text-white transition-colors duration-150 hover:bg-[#1A35A6] ${focus}`}
            >
              Back to mentor search
            </Link>
          </section>
        ) : (
          <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_380px] items-start">
            <div className="min-w-0 space-y-6">
              <section className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h2 className="text-lg font-extrabold tracking-[-0.015em]">
                    Your review status
                  </h2>
                  {data && <StatusBadge status={data.credential_status} />}
                </div>
                <p className="mt-2 text-sm text-[#5B6680]">
                  A rejected kind may be submitted again with clearer evidence. A
                  second claim of the same kind stays blocked while one is pending.
                </p>
              </section>

              <section className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5">
                <h2 className="text-lg font-extrabold tracking-[-0.015em]">Your claims</h2>
                {error && (
                  <div
                    role="alert"
                    className="mt-3 rounded-[4px] border-[1.5px] border-l-[6px] border-[#B8322A] bg-[#FFF5F4] px-3.5 py-2.5 text-sm font-semibold text-[#7D1F19]"
                  >
                    {error}
                  </div>
                )}
                {!data ? (
                  <div className="mt-4">
                    <StudySkeleton rows={2} label="Loading claims…" />
                  </div>
                ) : data.items.length === 0 ? (
                  <p
                    className="mt-3 rounded-[4px] border-[1.5px] border-dashed border-[#C5CEDF] bg-[#F7F9FC] p-5 text-sm text-[#5B6680]"
                    data-testid="credentials-empty"
                  >
                    No claims yet. Submit your first piece of evidence on the right.
                  </p>
                ) : (
                  <ul className="mt-4 space-y-3" data-testid="credentials-list">
                    {data.items.map(item => (
                      <li
                        key={item.id}
                        data-testid="credential-item"
                        className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-4 transition-colors duration-150 hover:border-[#18223B]"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <h3 className="text-base font-extrabold tracking-[-0.01em]">
                            {kindLabel(item.kind)}
                          </h3>
                          <StatusBadge status={item.status} />
                        </div>
                        <p className="mt-2 text-sm whitespace-pre-wrap text-[#18223B]">
                          {item.evidence}
                        </p>
                        <p className="mt-2 text-xs text-[#5B6680]">
                          Submitted {stamp(item.submitted_at)}
                        </p>
                        {item.decision_reason && (
                          <p
                            className="mt-2.5 rounded-[4px] border-l-[3px] border-[#FFE45C] bg-[#F7F9FC] px-3 py-2 text-xs text-[#18223B]"
                            data-testid="credential-decision-reason"
                          >
                            <strong className="font-bold">Reviewer:</strong> {item.decision_reason}
                          </p>
                        )}
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            </div>

            <section className="min-w-0 lg:sticky lg:top-20 rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-5 shadow-[6px_6px_0_#2346D5]">
              <h2 className="text-lg font-extrabold tracking-[-0.015em]">Submit evidence</h2>
              <form className="mt-4 space-y-4" onSubmit={submit} data-testid="credential-form">
                <div>
                  <label htmlFor="credential-kind" className="block text-xs font-bold text-[#18223B]">
                    Claim type
                  </label>
                  <select
                    id="credential-kind"
                    value={kind}
                    onChange={event => setKind(event.target.value as CredentialKind)}
                    className={`mt-1 w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-white px-3 py-2 text-sm font-medium text-[#18223B] ${focus}`}
                  >
                    {KIND_OPTIONS.map(option => (
                      <option key={option.value} value={option.value}>
                        {option.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="credential-evidence" className="block text-xs font-bold text-[#18223B]">
                    Evidence
                  </label>
                  <textarea
                    id="credential-evidence"
                    rows={5}
                    maxLength={1000}
                    value={evidence}
                    onChange={event => setEvidence(event.target.value)}
                    placeholder="Describe the document or experience an administrator can check."
                    className={`mt-1 w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm text-[#18223B] ${focus}`}
                  />
                  <p className="mt-1 text-xs text-[#5B6680] tabular-nums">
                    {evidence.trim().length}/1,000 characters. At least 3.
                  </p>
                </div>
                {formError && (
                  <p role="alert" className="text-sm font-semibold text-[#B8322A]">
                    {formError}
                  </p>
                )}
                {notice && (
                  <p role="status" className="text-sm font-semibold text-[#1E6B45]">
                    {notice}
                  </p>
                )}
                <button
                  type="submit"
                  data-testid="credential-submit"
                  disabled={saving}
                  className={`w-full rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] px-4 py-2.5 text-sm font-bold text-white transition-colors duration-150 hover:bg-[#1A35A6] active:translate-y-px disabled:opacity-50 ${focus}`}
                >
                  {saving ? "Submitting…" : "Submit for review"}
                </button>
              </form>
            </section>
          </div>
        )}
      </div>
    </div>
  );
}

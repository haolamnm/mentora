"use client";

/**
 * Administrator credential queue (SCRUM-111 / UC-10, UC-11).
 * The queue is fetched only when the server says the session is an administrator;
 * everyone else gets a safe panel and no data. The server enforces the same rule.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import StatusBadge from "@/components/credentials/StatusBadge";
import {
  decideCredential,
  kindLabel,
  listCredentialQueue,
  type CredentialOutcome,
  type CredentialQueue,
  type CredentialStatus,
  type QueueItem,
} from "@/lib/credentials-api";
import { loadSession, loginHref, type SessionUser } from "@/lib/session";

const FILTERS: { value: CredentialStatus | ""; label: string }[] = [
  { value: "pending", label: "Pending" },
  { value: "approved", label: "Approved" },
  { value: "rejected", label: "Rejected" },
  { value: "", label: "All" },
];

const stamp = (iso: string) =>
  new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Ho_Chi_Minh",
  }).format(new Date(iso));

function ReviewRow({
  item,
  onDecided,
}: {
  item: QueueItem;
  onDecided: (outcome: CredentialOutcome, mentor: string) => Promise<void>;
}) {
  const [reason, setReason] = useState("");
  const [saving, setSaving] = useState<CredentialOutcome | "">("");
  const [error, setError] = useState("");

  const pending = item.status === "pending";

  async function decide(outcome: CredentialOutcome) {
    if (reason.trim().length < 3) {
      setError("Write a reason of at least 3 characters.");
      return;
    }
    setSaving(outcome);
    setError("");
    try {
      await decideCredential(item.id, outcome, reason.trim());
      await onDecided(outcome, item.mentor_name);
    } catch (problem) {
      setError((problem as Error).message);
    } finally {
      setSaving("");
    }
  }

  return (
    <li
      data-testid="admin-item"
      className="rounded-lg border border-slate-200 bg-white p-4"
    >
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="text-sm font-semibold">
            {item.mentor_name}{" "}
            <span className="font-normal text-slate-500">
              {item.mentor_email ?? "no email on file"}
            </span>
          </h3>
          <p className="mt-1 text-xs text-slate-500">
            {kindLabel(item.kind)} · submitted {stamp(item.submitted_at)}
          </p>
        </div>
        <StatusBadge status={item.status} />
      </div>

      <p className="mt-3 border-l-2 border-slate-200 pl-3 text-sm whitespace-pre-wrap text-slate-700">
        {item.evidence}
      </p>
      <p className="mt-2 text-xs text-slate-500">
        Mentor badge after this decision: <StatusBadge status={item.credential_status} />
      </p>

      {pending ? (
        <div className="mt-4 space-y-2">
          <label
            htmlFor={`reason-${item.id}`}
            className="block text-xs font-semibold text-slate-700"
          >
            Decision reason
          </label>
          <textarea
            id={`reason-${item.id}`}
            rows={2}
            maxLength={1000}
            value={reason}
            onChange={event => setReason(event.target.value)}
            placeholder="What did you check, and what did you decide?"
            className="w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm"
            data-testid="decision-reason"
          />
          {error && (
            <p role="alert" className="text-sm text-rose-700">
              {error}
            </p>
          )}
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              data-testid="decision-approve"
              disabled={saving !== ""}
              onClick={() => void decide("approved")}
              className="rounded bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-600 disabled:opacity-50"
            >
              {saving === "approved" ? "Approving…" : "Approve"}
            </button>
            <button
              type="button"
              data-testid="decision-reject"
              disabled={saving !== ""}
              onClick={() => void decide("rejected")}
              className="rounded border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-50 disabled:opacity-50"
            >
              {saving === "rejected" ? "Rejecting…" : "Reject"}
            </button>
          </div>
        </div>
      ) : (
        <p className="mt-3 text-xs text-slate-500">
          Decided claims are read-only; the audit row keeps the reviewer,
          outcome and reason.
        </p>
      )}
    </li>
  );
}

export default function AdminCredentialsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [ready, setReady] = useState(false);
  const [filter, setFilter] = useState<CredentialStatus | "">("pending");
  const [queue, setQueue] = useState<CredentialQueue | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    try {
      setQueue(await listCredentialQueue(filter));
      setError("");
    } catch (problem) {
      setError((problem as Error).message);
    }
  }, [filter]);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(
            loginHref("/admin", session.expired ? "expired" : "signin"),
          );
          return;
        }
        setUser(session.user);
        if (session.user.role === "admin") await load();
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

  async function refreshAfterDecision(outcome: CredentialOutcome, mentor: string) {
    setNotice(
      `${mentor}'s claim was ${outcome}. The mentor badge and the audit row now reflect it.`,
    );
    await load();
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl">
        <header className="mb-8 flex flex-wrap items-end justify-between gap-3 border-b border-slate-200 pb-4">
          <div>
            <p className="text-[11px] font-semibold tracking-[0.16em] text-slate-500 uppercase">
              Administration
            </p>
            <h1 className="mt-1 text-2xl font-bold tracking-tight">
              Credential review
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              Read the evidence, then record one decision with a written reason.
              Nobody reviews their own evidence, and a decided claim cannot be
              decided again.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {user?.role === "admin" && (
              <Link
                href="/admin/resources"
                className="rounded border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
              >
                Resources &amp; course catalogue
              </Link>
            )}
            <Link
              href="/discover"
              className="rounded border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
            >
              Back to mentor search
            </Link>
          </div>
        </header>

        {!ready ? (
          <p className="text-sm text-slate-500" aria-busy="true">
            Checking your account…
          </p>
        ) : !user ? (
          <p className="text-sm text-slate-500">Taking you to sign in…</p>
        ) : user.role !== "admin" ? (
          <section
            role="status"
            data-testid="admin-unavailable"
            className="rounded-xl border border-slate-200 bg-white p-6"
          >
            <h2 className="text-base font-semibold">
              This area is for administrators
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Your account is signed in as a {user.role}. The credential queue is
              not shown here, and the server would refuse the request anyway.
            </p>
            <Link
              href="/discover"
              className="mt-4 inline-block rounded bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-700"
            >
              Back to mentor search
            </Link>
          </section>
        ) : (
          <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap gap-1" role="group" aria-label="Filter by status">
                {FILTERS.map(option => (
                  <button
                    key={option.label}
                    type="button"
                    aria-pressed={filter === option.value}
                    onClick={() => setFilter(option.value)}
                    className={`rounded border px-3 py-1.5 text-xs font-semibold ${
                      filter === option.value
                        ? "border-slate-900 bg-slate-900 text-white"
                        : "border-slate-300 bg-white text-slate-700 hover:bg-slate-100"
                    }`}
                  >
                    {option.label}
                  </button>
                ))}
              </div>
              {queue && (
                <p className="text-xs text-slate-500" data-testid="admin-total">
                  {queue.total} {queue.total === 1 ? "claim" : "claims"}
                </p>
              )}
            </div>

            {error && (
              <div
                role="alert"
                className="rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800"
              >
                {error}
              </div>
            )}
            {notice && (
              <p role="status" className="text-sm text-emerald-800">
                {notice}
              </p>
            )}

            {!queue ? (
              <p className="text-sm text-slate-500" aria-busy="true">
                Loading the queue…
              </p>
            ) : queue.items.length === 0 ? (
              <p
                className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-500"
                data-testid="admin-empty"
              >
                No claims with this status.
              </p>
            ) : (
              <ul className="space-y-3" data-testid="admin-queue">
                {queue.items.map(item => (
                  <ReviewRow
                    key={item.id}
                    item={item}
                    onDecided={refreshAfterDecision}
                  />
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </main>
  );
}

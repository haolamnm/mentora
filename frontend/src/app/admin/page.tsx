"use client";

/**
 * Administrator credential queue (SCRUM-111 / UC-10, UC-11).
 * The queue is fetched only when the server says the session is an administrator;
 * everyone else gets a safe panel and no data. The server enforces the same rule.
 */
import Link from "next/link";
import AdminNav from "@/components/admin/AdminNav";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import StatusBadge from "@/components/credentials/StatusBadge";
import StudySkeleton from "@/components/StudySkeleton";
import {
  decideCredential,
  kindLabel,
  listCredentialQueue,
  type CredentialOutcome,
  type CredentialQueue,
  type CredentialStatus,
  type QueueItem,
} from "@/lib/credentials-api";
import { grotesk } from "@/lib/fonts";
import { loadSession, loginHref, type SessionUser } from "@/lib/session";

const FILTERS: { value: CredentialStatus | ""; label: string }[] = [
  { value: "pending", label: "Pending" },
  { value: "approved", label: "Approved" },
  { value: "rejected", label: "Rejected" },
  { value: "", label: "All" },
];

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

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
      className={`rounded-[4px] bg-white p-5 transition-colors duration-150 ${
        pending
          ? "border-[1.5px] border-[#18223B] shadow-[4px_4px_0_#2346D5]"
          : "border-[1.5px] border-[#DCE2EE] hover:border-[#18223B]"
      }`}
    >
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="text-base font-extrabold tracking-[-0.01em] text-[#18223B]">
            {item.mentor_name}{" "}
            <span className="font-medium text-xs text-[#5B6680]">
              {item.mentor_email ?? "no email on file"}
            </span>
          </h3>
          <p className="mt-1 text-xs font-medium text-[#5B6680]">
            {kindLabel(item.kind)} · submitted {stamp(item.submitted_at)}
          </p>
        </div>
        <StatusBadge status={item.status} />
      </div>

      <blockquote className="mt-3 border-l-[3px] border-[#FFE45C] bg-[#F7F9FC] px-3.5 py-2.5 text-sm whitespace-pre-wrap text-[#18223B]">
        {item.evidence}
      </blockquote>
      <p className="mt-2.5 text-xs font-medium text-[#5B6680] flex flex-wrap items-center gap-2">
        <span>Mentor badge after this decision:</span>
        <StatusBadge status={item.credential_status} />
      </p>

      {pending ? (
        <div className="mt-4 space-y-2.5 border-t border-[#DCE2EE] pt-4">
          <label
            htmlFor={`reason-${item.id}`}
            className="block text-xs font-bold text-[#18223B]"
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
            className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm text-[#18223B] focus:border-[#2346D5] focus:outline-none ${focus}`}
            data-testid="decision-reason"
          />
          {error && (
            <p role="alert" className="text-sm font-semibold text-[#B8322A]">
              {error}
            </p>
          )}
          <div className="flex flex-wrap gap-2.5 pt-0.5">
            <button
              type="button"
              data-testid="decision-approve"
              disabled={saving !== ""}
              onClick={() => void decide("approved")}
              className={`rounded-[5px] border-[1.5px] border-[#1E6B45] bg-[#1E6B45] px-4 py-1.5 text-xs font-bold text-white transition-all duration-150 hover:bg-[#175536] active:translate-y-px disabled:opacity-50 ${focus}`}
            >
              {saving === "approved" ? "Approving…" : "Approve"}
            </button>
            <button
              type="button"
              data-testid="decision-reject"
              disabled={saving !== ""}
              onClick={() => void decide("rejected")}
              className={`rounded-[5px] border-[1.5px] border-[#B8322A] bg-white px-4 py-1.5 text-xs font-bold text-[#B8322A] transition-all duration-150 hover:bg-[#FDECEA] active:translate-y-px disabled:opacity-50 ${focus}`}
            >
              {saving === "rejected" ? "Rejecting…" : "Reject"}
            </button>
          </div>
        </div>
      ) : (
        <p className="mt-3 text-xs text-[#5B6680]">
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
    <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip px-4 py-9 text-[#18223B] sm:px-8`}>
      <div className="mx-auto max-w-[1060px]">
        {user?.role === "admin" ? (
          <>
            <AdminNav current="credentials" userName={user.name} counts={queue && filter === "pending" ? { credentials: queue.total } : {}} />
            <p className="-mt-2 mb-6 text-sm text-[#5B6680] max-w-[65ch]">
              Read the evidence, then record one decision with a written reason. Nobody
              reviews their own evidence, and a decided claim cannot be decided again.
            </p>
          </>
        ) : (
          <h1 className="mb-6 text-3xl font-extrabold tracking-[-0.03em]">Administration</h1>
        )}

        {!ready ? (
          <StudySkeleton rows={3} label="Checking your account…" />
        ) : !user ? (
          <p className="text-sm text-[#5B6680]">Taking you to sign in…</p>
        ) : user.role !== "admin" ? (
          <section
            role="status"
            data-testid="admin-unavailable"
            className="rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-6 shadow-[5px_5px_0_#2346D5]"
          >
            <h2 className="text-lg font-extrabold tracking-[-0.015em]">
              This area is for administrators
            </h2>
            <p className="mt-2 text-sm text-[#5B6680] max-w-[60ch]">
              Your account is signed in as a {user.role}. The credential queue is
              not shown here, and the server would refuse the request anyway.
            </p>
            <Link
              href="/discover"
              className={`mt-4 inline-block rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] px-4 py-2 text-xs font-bold text-white transition-colors duration-150 hover:bg-[#1A35A6] ${focus}`}
            >
              Back to mentor search
            </Link>
          </section>
        ) : (
          <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap gap-1.5" role="group" aria-label="Filter by status">
                {FILTERS.map(option => (
                  <button
                    key={option.label}
                    type="button"
                    aria-pressed={filter === option.value}
                    onClick={() => setFilter(option.value)}
                    className={`rounded-[5px] border-[1.5px] px-3.5 py-1.5 text-xs font-bold transition-all duration-150 active:translate-y-px ${
                      filter === option.value
                        ? "border-[#18223B] bg-[#18223B] text-white"
                        : "border-[#C5CEDF] bg-white text-[#18223B] hover:border-[#18223B] hover:bg-[#EEF1F7]"
                    } ${focus}`}
                  >
                    {option.label}
                  </button>
                ))}
              </div>
              {queue && (
                <p className="text-xs font-bold text-[#5B6680] tabular-nums" data-testid="admin-total">
                  {queue.total} {queue.total === 1 ? "claim" : "claims"}
                </p>
              )}
            </div>

            {error && (
              <div
                role="alert"
                className="rounded-[4px] border-[1.5px] border-l-[6px] border-[#B8322A] bg-[#FFF5F4] px-4 py-3 text-sm font-semibold text-[#7D1F19]"
              >
                {error}
              </div>
            )}
            {notice && (
              <p role="status" className="rounded-[4px] border-[1.5px] border-l-[6px] border-[#1E6B45] bg-[#E8F4EC] px-4 py-3 text-sm font-semibold text-[#174F34]">
                {notice}
              </p>
            )}

            {!queue ? (
              <StudySkeleton rows={3} label="Loading the queue…" />
            ) : queue.items.length === 0 ? (
              <p
                className="rounded-[4px] border-[1.5px] border-dashed border-[#C5CEDF] bg-white p-6 text-sm text-[#5B6680]"
                data-testid="admin-empty"
              >
                No claims with this status.
              </p>
            ) : (
              <ul className="space-y-4" data-testid="admin-queue">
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
    </div>
  );
}

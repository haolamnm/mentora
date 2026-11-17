"use client";

/**
 * Completed-session review screen (SCRUM-87 / FG7 / UC-08).
 * The browser collects three bounded ratings and a comment; eligibility, identity
 * and the reputation aggregate are decided by the server on every call.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useState } from "react";
import { ApiError } from "@/lib/api";
import {
  COMMENT_LIMIT,
  RATING_FIELDS,
  createReview,
  getReputation,
  listEligibleReviews,
  type EligibleReview,
  type RatingKey,
  type Reputation,
} from "@/lib/reviews-api";
import {
  loadSession,
  loginHref,
  type SessionUser,
} from "@/lib/session";

const stamp = (iso: string) =>
  new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Ho_Chi_Minh",
  }).format(new Date(iso));

type Ratings = Record<RatingKey, number>;

const EMPTY_RATINGS: Ratings = {
  clarity_rating: 0,
  patience_rating: 0,
  punctuality_rating: 0,
};

function RatingGroup({
  fieldKey,
  label,
  hint,
  value,
  onChange,
  disabled,
}: {
  fieldKey: RatingKey;
  label: string;
  hint: string;
  value: number;
  onChange: (value: number) => void;
  disabled: boolean;
}) {
  return (
    <fieldset className="rounded-lg border border-slate-200 p-3" disabled={disabled}>
      <legend className="px-1 text-sm font-semibold">{label}</legend>
      <p className="mt-1 text-xs text-slate-500">{hint}</p>
      <div className="mt-2 flex gap-1" role="group" aria-label={`${label} rating`}>
        {[1, 2, 3, 4, 5].map((rating) => (
          <button
            key={rating}
            type="button"
            data-testid={`rating-${fieldKey}-${rating}`}
            aria-pressed={value === rating}
            aria-label={`${label} ${rating} out of 5`}
            onClick={() => onChange(rating)}
            className={`h-9 w-9 rounded border text-sm font-semibold ${
              value === rating
                ? "border-slate-900 bg-slate-900 text-white"
                : "border-slate-300 bg-white text-slate-700 hover:bg-slate-100"
            }`}
          >
            {rating}
          </button>
        ))}
      </div>
    </fieldset>
  );
}

function ReviewForm({
  item,
  onSaved,
  onUnavailable,
}: {
  item: EligibleReview;
  onSaved: (item: EligibleReview, message: string) => Promise<void>;
  onUnavailable: (message: string) => Promise<void>;
}) {
  const [ratings, setRatings] = useState<Ratings>(EMPTY_RATINGS);
  const [comment, setComment] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const complete = RATING_FIELDS.every((field) => ratings[field.key] > 0);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    if (!complete) {
      setError("Choose a rating from 1 to 5 for clarity, patience and punctuality.");
      return;
    }
    const trimmed = comment.trim();
    if (trimmed.length > COMMENT_LIMIT) {
      setError(`Keep the comment within ${COMMENT_LIMIT} characters.`);
      return;
    }
    setSaving(true);
    try {
      await createReview(item.booking_id, {
        clarity_rating: ratings.clarity_rating,
        patience_rating: ratings.patience_rating,
        punctuality_rating: ratings.punctuality_rating,
        comment: trimmed,
      });
      setRatings(EMPTY_RATINGS);
      setComment("");
      setNotice("Review saved. Thank you for helping the next learner choose well.");
      await onSaved(item, "Review saved for this session.");
    } catch (problem) {
      const message = (problem as Error).message;
      setError(message);
      if (
        problem instanceof ApiError &&
        ["review_exists", "session_cancelled", "session_not_completed", "booking_not_found"].includes(
          problem.code ?? "",
        )
      ) {
        await onUnavailable(message);
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <form
      data-testid="review-form"
      onSubmit={submit}
      className="mt-4 space-y-3 rounded-lg border border-slate-200 bg-white p-4"
    >
      <div className="grid gap-3 sm:grid-cols-3">
        {RATING_FIELDS.map((field) => (
          <RatingGroup
            key={field.key}
            fieldKey={field.key}
            label={field.label}
            hint={field.hint}
            value={ratings[field.key]}
            disabled={saving}
            onChange={(rating) =>
              setRatings((current) => ({ ...current, [field.key]: rating }))
            }
          />
        ))}
      </div>

      <div>
        <label htmlFor={`comment-${item.booking_id}`} className="text-sm font-semibold">
          Comment <span className="font-normal text-slate-500">(optional)</span>
        </label>
        <textarea
          id={`comment-${item.booking_id}`}
          data-testid="review-comment"
          rows={4}
          maxLength={COMMENT_LIMIT}
          value={comment}
          disabled={saving}
          onChange={(event) => setComment(event.target.value)}
          placeholder="What helped you learn? Keep private information out of the review."
          className="mt-1 w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm"
        />
        <p className="mt-1 text-xs text-slate-500">
          {comment.trim().length} / {COMMENT_LIMIT} characters. Reviews are shown to
          other learners; do not include personal or contact details.
        </p>
      </div>

      {error && (
        <p role="alert" className="rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800">
          {error}
        </p>
      )}
      {notice && (
        <p role="status" data-testid="review-success" className="rounded border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800">
          {notice}
        </p>
      )}

      <button
        type="submit"
        disabled={saving || !complete}
        className="rounded bg-slate-900 px-3 py-2 text-sm font-semibold text-white hover:bg-slate-700 disabled:opacity-50"
      >
        {saving ? "Submitting…" : "Submit review"}
      </button>
    </form>
  );
}

function ReputationPanel({ reputation }: { reputation: Reputation | null }) {
  return (
    <section data-testid="reputation-panel" className="rounded-xl border border-slate-200 bg-white p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-base font-semibold">Mentor reputation</h2>
        {reputation && (
          <span className="text-xs font-semibold text-slate-500">
            {reputation.review_count} review{reputation.review_count === 1 ? "" : "s"}
          </span>
        )}
      </div>
      {!reputation ? (
        <p className="mt-2 text-sm text-slate-500">
          Complete a session to see its mentor&apos;s stored-review averages here.
        </p>
      ) : reputation.review_count === 0 ? (
        <p className="mt-2 text-sm text-slate-500">No stored reviews yet for this mentor.</p>
      ) : (
        <>
          <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              ["Overall", reputation.overall],
              ["Clarity", reputation.clarity],
              ["Patience", reputation.patience],
              ["Punctuality", reputation.punctuality],
            ].map(([label, value]) => (
              <div key={String(label)} className="rounded-lg bg-slate-50 p-3">
                <span className="block text-xs text-slate-500">{label}</span>
                <strong className="text-xl">{Number(value).toFixed(2)}</strong>
                <span className="text-xs text-slate-500"> / 5</span>
              </div>
            ))}
          </div>
          <p className="mt-3 text-xs text-slate-500">
            Averages come from stored reviews for this mentor. They are a guide, not a
            verified measure of teaching quality or a mastery proof.
          </p>
        </>
      )}
    </section>
  );
}

export default function ReviewsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [ready, setReady] = useState(false);
  const [eligible, setEligible] = useState<EligibleReview[] | null>(null);
  const [reputation, setReputation] = useState<Reputation | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadReputation = useCallback(async (mentorId: string) => {
    try {
      setReputation(await getReputation(mentorId));
    } catch {
      setReputation(null);
    }
  }, []);

  const load = useCallback(async () => {
    const rows = await listEligibleReviews();
    setEligible(rows);
    if (rows.length > 0) {
      await loadReputation(rows[0].mentor_id);
      return;
    }
    const kept = new URLSearchParams(location.search).get("mentor");
    if (kept) await loadReputation(kept);
  }, [loadReputation]);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(loginHref("/reviews", session.expired ? "expired" : "signin"));
          return;
        }
        setUser(session.user);
        if (session.user.role === "learner") await load();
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

  async function afterSave(item: EligibleReview) {
    setEligible((rows) => (rows ?? []).filter((row) => row.booking_id !== item.booking_id));
    setNotice("Review saved for this session.");
    history.replaceState(null, "", `/reviews?mentor=${encodeURIComponent(item.mentor_id)}`);
    await loadReputation(item.mentor_id);
  }

  async function afterUnavailable(message: string) {
    setNotice(message);
    try {
      await load();
    } catch {
      /* the next explicit action retries */
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-3xl">
        <header className="mb-8 flex flex-wrap items-end justify-between gap-3 border-b border-slate-200 pb-4">
          <div>
            <p className="text-[11px] font-semibold tracking-[0.16em] text-slate-500 uppercase">
              Learner account
            </p>
            <h1 className="mt-1 text-2xl font-bold tracking-tight">Session reviews</h1>
            <p className="mt-1 text-sm text-slate-600">
              Review a completed session once. Ratings are separate for clarity,
              patience and punctuality.
            </p>
          </div>
          <Link
            href="/learn"
            className="rounded border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
          >
            Back to study room
          </Link>
        </header>

        {!ready ? (
          <p className="text-sm text-slate-500" aria-busy="true">
            Checking your account…
          </p>
        ) : !user ? (
          <p className="text-sm text-slate-500">Taking you to sign in…</p>
        ) : user.role !== "learner" ? (
          <section
            role="status"
            data-testid="reviews-unavailable"
            className="rounded-xl border border-slate-200 bg-white p-6"
          >
            <h2 className="text-base font-semibold">Reviews are written by learners</h2>
            <p className="mt-2 text-sm text-slate-600">
              Your account is signed in as a {user.role}. Mentors receive reviews but
              cannot submit them here; an administrator cannot review on a learner&apos;s
              behalf.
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
            {error && (
              <p role="alert" className="rounded border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800">
                {error}
              </p>
            )}
            {notice && (
              <p role="status" className="rounded border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800">
                {notice}
              </p>
            )}

            <section className="rounded-xl border border-slate-200 bg-white p-6">
              <h2 className="text-base font-semibold">Waiting for your review</h2>
              {!eligible ? (
                <p className="mt-3 text-sm text-slate-500" aria-busy="true">
                  Loading completed sessions…
                </p>
              ) : eligible.length === 0 ? (
                <div data-testid="reviews-empty" className="mt-3 rounded-lg bg-slate-50 p-4">
                  <p className="text-sm font-semibold">Nothing to review right now.</p>
                  <p className="mt-1 text-sm text-slate-600">
                    A session appears here after you and your mentor complete it. If you
                    already reviewed a session, it stays reviewed once.
                  </p>
                  <Link
                    href="/booking"
                    className="mt-3 inline-block rounded border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                  >
                    Open my sessions
                  </Link>
                </div>
              ) : (
                <ul className="mt-4 space-y-4">
                  {eligible.map((item) => (
                    <li key={item.booking_id} data-testid="review-item">
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <h3 className="text-sm font-semibold">{item.topic}</h3>
                          <p className="mt-1 text-xs text-slate-500">
                            {item.mentor_name} · {stamp(item.starts_at)} →{" "}
                            {stamp(item.ends_at)}
                          </p>
                        </div>
                        <span className="rounded bg-emerald-50 px-2 py-1 text-xs font-semibold text-emerald-800">
                          Completed · one review
                        </span>
                      </div>
                      <ReviewForm
                        item={item}
                        onSaved={afterSave}
                        onUnavailable={afterUnavailable}
                      />
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <ReputationPanel reputation={reputation} />
          </div>
        )}
      </div>
    </main>
  );
}

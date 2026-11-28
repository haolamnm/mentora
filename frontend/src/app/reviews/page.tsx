"use client";

/**
 * Review a completed session (UC-08, S4-33 SCRUM-85). A learner rates clarity,
 * patience and punctuality once per completed session; the server enforces
 * eligibility and the one-review rule. ?booking=<id> focuses one session (from the
 * wrap-up page).
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import StudySkeleton from "@/components/StudySkeleton";
import styles from "@/components/study/study.module.css";
import p from "@/components/progress/progress.module.css";
import { grotesk } from "@/lib/fonts";
import {
  CRITERIA, isDuplicateReview, listEligibleReviews, submitReview,
  type Criterion, type EligibleReview, type ReviewRecord,
} from "@/lib/review-api";
import { isUnauthenticated, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";
import { sessionWhen } from "@/lib/use-study-session";

type Done = { item: EligibleReview; review: ReviewRecord | null };
type Scores = Partial<Record<Criterion, number>>;

function ReviewForm({ item, focused, first, onDone }: { item: EligibleReview; focused: boolean; first: boolean; onDone: (d: Done) => void }) {
  const [open, setOpen] = useState(first);
  const [scores, setScores] = useState<Scores>({});
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const complete = CRITERIA.every(c => scores[c.key]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!complete) return;
    setBusy(true); setError("");
    try {
      const review = await submitReview(item.booking_id, {
        clarity_rating: scores.clarity!, patience_rating: scores.patience!, punctuality_rating: scores.punctuality!, comment: comment.trim(),
      });
      onDone({ item, review });
    } catch (e) {
      if (isDuplicateReview(e)) onDone({ item, review: null });
      else setError((e as Error).message);
    } finally { setBusy(false); }
  }

  const id = item.booking_id;
  return (
    <li className={p.reviewCard} data-focus={focused} data-testid="review-item">
      <div className={p.reviewHead}>
        <div>
          <h3>{item.topic}</h3>
          <p>with {item.mentor_name} · {sessionWhen(item)}</p>
        </div>
        <Avatar id={item.mentor_name} name={item.mentor_name} url={null} size={40} />
      </div>
      {!open ? <button type="button" className={p.open} onClick={() => setOpen(true)} aria-label={`Rate this session: ${item.topic}`}>Rate this session</button> :
      <form className={p.reviewForm} onSubmit={e => void submit(e)} aria-label={`Review ${item.topic}`}>
        {CRITERIA.map(c => (
          <fieldset key={c.key} className={p.scale}>
            <legend>{c.label}<span>{c.question}</span></legend>
            <div className={p.marks}>
              {[1, 2, 3, 4, 5].map(n => (
                <label key={n} className={p.mark}>
                  <input type="radio" name={`${id}-${c.key}`} value={n} checked={scores[c.key] === n} disabled={busy}
                    aria-label={`${c.label} ${n} of 5`} onChange={() => setScores(s => ({ ...s, [c.key]: n }))} />
                  <span aria-hidden="true">{n}</span>
                </label>
              ))}
            </div>
            <div className={p.ends} aria-hidden="true"><span>1 · {c.low}</span><span>5 · {c.high}</span></div>
          </fieldset>
        ))}
        <label className={p.comment}>
          Anything else? <span>Optional. Your mentor sees this with your name.</span>
          <textarea rows={3} maxLength={2000} value={comment} disabled={busy} onChange={e => setComment(e.target.value)} aria-label="Review comment" />
        </label>
        <div className={p.formFoot}>
          <button type="submit" className={styles.primary} disabled={!complete || busy}>{busy ? "Saving…" : "Submit review"}</button>
          <small>{complete ? "One review per session. It can't be changed after you submit." : "Rate all three to submit."}</small>
        </div>
        {error && <p role="alert" className={p.inlineError}>{error}</p>}
      </form>}
    </li>
  );
}

export default function ReviewsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [items, setItems] = useState<EligibleReview[]>([]);
  const [done, setDone] = useState<Done[]>([]);
  const [focus, setFocus] = useState("");
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    (async () => {
      const next = "/reviews" + location.search;
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) { router.replace(loginHref(next, session.expired ? "expired" : "signin")); return; }
        if (needsOnboarding(session.user)) { router.replace(`/onboarding?next=${encodeURIComponent(next)}`); return; }
        setUser(session.user);
        setFocus(new URLSearchParams(location.search).get("booking") || "");
        if (session.user.role !== "learner") { setStatus("ready"); return; }
        const list = await listEligibleReviews();
        if (!alive) return;
        setItems(list); setStatus("ready");
      } catch (e) {
        if (!alive) return;
        if (isUnauthenticated(e)) { router.replace(loginHref(next, "expired")); return; }
        setError((e as Error).message); setStatus("error");
      }
    })();
    return () => { alive = false; };
  }, [router]);

  if (status !== "ready" || !user) {
    return (
      <div className={`${styles.list} ${grotesk.className}`}>
        <div className={styles.listInner}>
          {status === "error"
            ? <div role="alert" className={styles.error}><span>{error}</span><button onClick={() => location.reload()}>Try again</button></div>
            : <StudySkeleton rows={2} label="Loading your sessions…" />}
        </div>
      </div>
    );
  }

  if (user.role !== "learner") {
    return (
      <div className={`${styles.list} ${grotesk.className}`}>
        <div className={styles.listInner}>
          <header className={styles.listHead}><h1>Session reviews</h1></header>
          <div className={styles.listEmpty} data-testid="reviews-learner-only">
            <h2>Learners write reviews</h2>
            <p>After a completed session, your learner can rate clarity, patience and punctuality. Your averages are on your progress page.</p>
            <Link className={styles.primary} href="/progress">See your progress</Link>
          </div>
        </div>
      </div>
    );
  }

  const ordered = [...items].sort((a, b) => (a.booking_id === focus ? -1 : b.booking_id === focus ? 1 : 0));
  const focusMissing = !!focus && !items.some(i => i.booking_id === focus) && !done.some(d => d.item.booking_id === focus);
  const finish = (d: Done) => { setItems(list => list.filter(i => i.booking_id !== d.item.booking_id)); setDone(list => [d, ...list]); };

  return (
    <div className={`${styles.list} ${p.page} ${grotesk.className}`}>
      <div className={styles.listInner}>
        <header className={styles.listHead}>
          <h1>Review your sessions</h1>
          <p>Three quick ratings help the next learner choose. Only sessions you ended in the study room can be reviewed, once each.</p>
        </header>

        <div aria-live="polite">
          {done.map(({ item, review }) => (
            <div key={item.booking_id} className={review ? styles.success : styles.banner} role="status" data-testid="review-done" style={{ marginTop: 16 }}>
              {review
                ? <span>Review saved for <strong>{item.topic}</strong>: clarity {review.clarity_rating}, patience {review.patience_rating}, punctuality {review.punctuality_rating}.</span>
                : <span><strong>{item.topic}</strong> already has a review. Each session can be reviewed once.</span>}
            </div>
          ))}
        </div>

        {focusMissing && (
          <div className={p.notice} role="note" data-testid="not-eligible">
            <strong>This session can&rsquo;t be reviewed right now.</strong>
            <p>It may already have your review, it was cancelled, or it hasn&rsquo;t been ended in the study room yet.</p>
          </div>
        )}

        {ordered.length === 0 ? (
          <div className={styles.listEmpty} data-testid="no-reviews">
            <h2>Nothing waiting for a review</h2>
            <p>When you end a session in the study room, it appears here so you can rate it.</p>
            <Link className={styles.primary} href="/progress">See your progress</Link>
          </div>
        ) : (
          <section className={styles.group} aria-labelledby="to-review">
            <h2 id="to-review">Waiting for your review <span>{ordered.length}</span></h2>
            <ul className={p.reviewList}>
              {ordered.map((item, i) => <ReviewForm key={item.booking_id} item={item} focused={item.booking_id === focus} first={i === 0} onDone={finish} />)}
            </ul>
          </section>
        )}
      </div>
    </div>
  );
}

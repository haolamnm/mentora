"use client";

/**
 * Study progress (UC-09, S4-33 SCRUM-85). Real aggregates from GET /api/progress:
 * completed sessions, hours and topics from the caller's own stored sessions, plus
 * revision sets. Learners see what is waiting for a review; mentors see their review
 * averages (GET /api/mentors/{id}/reputation). Not a measure of mastery.
 */
import TrustLadder from "@/components/trust/TrustLadder";
import { listMyCredentials } from "@/lib/credentials-api";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import StudySkeleton from "@/components/StudySkeleton";
import styles from "@/components/study/study.module.css";
import p from "@/components/progress/progress.module.css";
import { listBookings, type Booking } from "@/lib/booking-api";
import { grotesk } from "@/lib/fonts";
import {
  CRITERIA, getProgress, getReputation, hoursText, listEligibleReviews,
  type EligibleReview, type ProgressSummary, type Reputation,
} from "@/lib/review-api";
import { isUnauthenticated, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";
import { sessionWhen } from "@/lib/use-study-session";

type Data = { progress: ProgressSummary; past: Booking[]; bookings: Booking[]; toReview: EligibleReview[]; reputation: Reputation | null; credential: string };

function ReputationCard({ rep }: { rep: Reputation }) {
  if (rep.review_count === 0) {
    return <div className={styles.listEmpty} data-testid="reputation"><h2>No reviews yet</h2><p>After a completed session, your learner can rate clarity, patience and punctuality. Averages appear here.</p></div>;
  }
  return (
    <div className={p.reputation} data-testid="reputation">
      <div className={p.overall}>
        <strong>{rep.overall.toFixed(1)}</strong>
        <span>average of 5 · {rep.review_count} review{rep.review_count === 1 ? "" : "s"}</span>
      </div>
      <ul className={p.bars}>
        {CRITERIA.map(c => (
          <li key={c.key}>
            <span>{c.label}</span>
            <span className={p.bar} role="img" aria-label={`${c.label} ${rep[c.key].toFixed(1)} of 5`}><i style={{ width: `${(rep[c.key] / 5) * 100}%` }} /></span>
            <b>{rep[c.key].toFixed(1)}</b>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default function ProgressPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) { router.replace(loginHref("/progress", session.expired ? "expired" : "signin")); return; }
        if (needsOnboarding(session.user)) { router.replace("/onboarding?next=%2Fprogress"); return; }
        const me = session.user;
        const learner = me.role === "learner";
        const [progress, bookings, toReview, reputation, credential] = await Promise.all([
          getProgress(),
          listBookings(),
          learner ? listEligibleReviews() : Promise.resolve([]),
          me.role === "mentor" ? getReputation(me.id) : Promise.resolve(null),
          me.role === "mentor" ? listMyCredentials().then(c => c.credential_status).catch(() => "unverified") : Promise.resolve(""),
        ]);
        if (!alive) return;
        // /api/progress returns topics, not session ids: a confirmed booking whose topic is
        // in that list is shown as completed (contract handoff asks for a per-session list).
        const done = new Set(progress.topics);
        const past = bookings.filter(b => b.status === "confirmed" && done.has(b.topic))
          .sort((a, b) => b.starts_at.localeCompare(a.starts_at));
        setUser(me); setData({ progress, past, bookings, toReview, reputation, credential }); setError("");
      } catch (e) {
        if (!alive) return;
        if (isUnauthenticated(e)) { router.replace(loginHref("/progress", "expired")); return; }
        setError((e as Error).message);
      }
    })();
    return () => { alive = false; };
  }, [router, attempt]);

  if (!data || !user) {
    return (
      <div className={`${styles.list} ${grotesk.className}`}>
        <div className={styles.listInner}>
          {error
            ? <div role="alert" className={styles.error} data-testid="progress-error"><span>{error}</span><button onClick={() => { setError(""); setAttempt(a => a + 1); }}>Try again</button></div>
            : <StudySkeleton variant="stats" rows={2} label="Loading your progress…" />}
        </div>
      </div>
    );
  }

  const { progress, past, bookings, toReview, reputation, credential } = data;
  const mentor = user.role === "mentor";
  const empty = progress.completed_sessions === 0;

  return (
    <div className={`${styles.list} ${p.page} ${grotesk.className}`}>
      <div className={styles.listInner}>
        <header className={styles.listHead}>
          <h1>{mentor ? "Your mentoring so far" : "Your study progress"}</h1>
          <p>{mentor ? "Sessions you have run to the end, the topics you covered and what learners said." : "Sessions you finished, the time you spent and the topics you covered. Only sessions ended in the study room count."}</p>
        </header>

        <div className={p.ledger} data-testid="progress-stats">
          <div><strong data-testid="stat-sessions">{progress.completed_sessions}</strong><span>completed session{progress.completed_sessions === 1 ? "" : "s"}</span></div>
          <div><strong data-testid="stat-hours">{hoursText(progress.study_hours)}</strong><span>{mentor ? "mentoring time" : "study time"}</span></div>
          <div><strong data-testid="stat-revisions">{progress.revision_assets}</strong><span>revision set{progress.revision_assets === 1 ? "" : "s"} from Meowtor</span></div>
        </div>
        <p className={p.scope}>Counts your own stored sessions only. It shows effort, not how much you have mastered.</p>

        {empty && (
          <div className={styles.listEmpty} data-testid="progress-empty">
            <h2>Nothing completed yet</h2>
            <p>{mentor ? "When you and a learner end a session in the study room, it counts here." : "Book a session, meet in the study room and end it there. It counts here, with its topic."}</p>
            <Link className={styles.primary} href={mentor ? "/learn" : "/discover"}>{mentor ? "Your sessions" : "Find a mentor"}</Link>
          </div>
        )}

        {mentor && <div className={p.trust}><TrustLadder own credential_status={credential} review_count={reputation?.review_count} overall={reputation?.overall} /></div>}

        {mentor && reputation && (
          <section className={styles.group} aria-labelledby="rep-title">
            <h2 id="rep-title">What learners said</h2>
            <ReputationCard rep={reputation} />
          </section>
        )}

        {!mentor && toReview.length > 0 && (
          <section className={styles.group} aria-labelledby="review-title">
            <h2 id="review-title">Waiting for your review <span>{toReview.length}</span></h2>
            <ul data-testid="to-review">
              {toReview.map(item => (
                <li key={item.booking_id} className={styles.session}>
                  <Avatar id={bookings.find(b => b.id === item.booking_id)?.mentor_id ?? item.mentor_name} name={item.mentor_name} url={null} size={44} />
                  <div className={styles.sessionInfo}><h3>{item.topic}</h3><p>with {item.mentor_name} · {sessionWhen(item)}</p></div>
                  <Link className={styles.primary} href={`/reviews?booking=${encodeURIComponent(item.booking_id)}`}>Rate this session</Link>
                </li>
              ))}
            </ul>
          </section>
        )}

        {progress.topics.length > 0 && (
          <section className={styles.group} aria-labelledby="topics-title">
            <h2 id="topics-title">Topics covered <span>{progress.topics.length}</span></h2>
            <ul className={p.topics} data-testid="topics">{progress.topics.map(t => <li key={t}>{t}</li>)}</ul>
          </section>
        )}

        {past.length > 0 && (
          <section className={styles.group} aria-labelledby="history-title">
            <h2 id="history-title">Completed sessions <span>{past.length}</span></h2>
            <ul data-testid="history">
              {past.map(b => (
                <li key={b.id} className={styles.session}>
                  <Avatar id={mentor ? `learner-${b.learner_name}` : b.mentor_id} name={mentor ? b.learner_name : b.mentor_name} url={null} size={44} />
                  <div className={styles.sessionInfo}><h3>{b.topic}</h3><p>with {mentor ? b.learner_name : b.mentor_name} · {sessionWhen(b)}</p></div>
                  <Link className={styles.secondary} href={`/post-session?booking=${encodeURIComponent(b.id)}`}>Notes and revision</Link>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </div>
  );
}

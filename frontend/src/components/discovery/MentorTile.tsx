/**
 * Compact mentor tile for the "Compare" view of Find a mentor (Tri's review: learners want
 * to see many profiles at once and pick). Same facts as the deck card, shortened: who,
 * grade check, fit points, the fit verdict with its two strongest reasons, and courses.
 */
import Link from "next/link";
import type { ReactNode } from "react";
import { levelText, type DiscoveryQuery } from "@/lib/discovery-api";
import { explainFit } from "@/lib/fit-reasons";
import type { MentorView } from "@/lib/mentor-preview";
import Avatar from "./Avatar";
import styles from "./grid.module.css";

function Check({ status }: { status: string }) {
  if (status === "verified" || status === "approved") return <span className={`${styles.check} ${styles.checked}`}>✓ Grades checked</span>;
  if (status === "pending") return <span className={styles.check}>Grade check in progress</span>;
  return <span className={styles.check}>Grades not checked yet</span>;
}

export default function MentorTile({ mentor, query, rank, action }: { mentor: MentorView; query: DiscoveryQuery; rank: number; action?: ReactNode }) {
  const fit = explainFit(mentor, query);
  const reasons = fit.reasons.filter(r => r.good).slice(0, 2);
  const record = mentor.track_record;
  return (
    <article className={styles.tile} aria-labelledby={`tile-${mentor.user_id}`} data-testid="mentor-tile">
      <header className={styles.head}>
        <Avatar id={mentor.user_id} name={mentor.name} url={mentor.avatar_url} size={52} />
        <div className={styles.who}>
          <h2 id={`tile-${mentor.user_id}`}><Link href={`/mentors/${mentor.user_id}`}>{mentor.name}</Link></h2>
          <p>{[levelText(mentor.school_level), mentor.headline].filter(Boolean).join(" · ")}</p>
        </div>
        <div className={styles.score} title={mentor.match.label} aria-label={`${mentor.match.score} fit points out of 100`}>
          <strong>{mentor.match.score}</strong><small>fit</small>
        </div>
      </header>
      <p className={styles.meta}><span className={styles.rank}>#{rank}</span><Check status={mentor.match.credential_status} />
        <span>{record.sessions_completed > 0 ? `${record.sessions_completed} sessions` : "New on Mentora"}</span></p>
      <div className={`${styles.fit} ${styles[fit.tone] ?? ""}`}>
        <strong>{fit.verdict}</strong>
        {reasons.length > 0 && <ul>{reasons.map(r => <li key={r.text}>{r.text}</li>)}</ul>}
      </div>
      {mentor.courses.length + mentor.subjects.length > 0 && (
        <ul className={styles.chips} aria-label="Can help with">
          {[...mentor.courses.map(c => c.toUpperCase()), ...mentor.subjects].slice(0, 5).map(c => <li key={c}>{c}</li>)}
        </ul>
      )}
      <footer className={styles.actions}>
        <Link className={styles.secondary} href={`/mentors/${mentor.user_id}`}>Profile</Link>
        {action}
      </footer>
    </article>
  );
}

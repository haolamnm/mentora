import Link from "next/link";
import { bookingHref, credentialText, type DiscoveryQuery, type MentorResult } from "@/lib/discovery-api";
import styles from "./discovery.module.css";

type Props = { mentor: MentorResult | null; query: DiscoveryQuery; canBook: boolean };

/** Public-safe profile view built only from the stored profile returned by GET /api/mentors. */
export default function MentorProfilePanel({ mentor, query, canBook }: Props) {
  if (!mentor) {
    return (
      <aside className={styles.panel} aria-label="Mentor profile">
        <p className={styles.eyebrow}>Profile</p>
        <p className={styles.muted}>Select a mentor to see their stored profile and why they were ranked here.</p>
      </aside>
    );
  }
  const { signals } = mentor.match;
  return (
    <aside className={styles.panel} aria-label={`${mentor.name} profile`} data-testid="mentor-profile">
      <p className={styles.eyebrow}>Mentor profile</p>
      <h2>{mentor.name}</h2>
      <p>{mentor.bio || "No biography yet."}</p>
      <dl>
        <dt>Courses</dt><dd>{mentor.courses.map(c => c.toUpperCase()).join(", ") || "—"}</dd>
        <dt>Subjects</dt><dd>{mentor.subjects.join(", ") || "—"}</dd>
        <dt>Level</dt><dd>{mentor.school_level ? mentor.school_level.replace("_", " ") : "—"}</dd>
        <dt>Open slots</dt><dd>{mentor.available_slots}</dd>
      </dl>
      <h3>Why this ranking</h3>
      <dl>
        <dt>Course</dt><dd>{signals.course_points} pts</dd>
        <dt>Goal terms</dt><dd>{signals.goal_points} pts</dd>
        <dt>Availability</dt><dd>{signals.availability_points} pts</dd>
        <dt>Total</dt><dd>{mentor.match.score} pts</dd>
      </dl>
      <p className={styles.muted}>{mentor.match.label}. Matching terms: {mentor.match.matched_terms.join(", ") || "none"}.</p>
      <p className={styles.notice}>{credentialText(mentor.match.credential_status)}. Grades and qualifications are not shown until an administrator reviews them.</p>
      {!canBook ? (
        <p className={styles.muted}>Only learner accounts can book sessions.</p>
      ) : mentor.available_slots === 0 ? (
        <>
          <button className={styles.primary} disabled>No open slots right now</button>
          <p className={styles.muted}>This mentor has no future availability. Check back later or choose another mentor.</p>
        </>
      ) : (
        <Link className={`${styles.button} ${styles.primary}`} href={bookingHref(mentor, query)}>
          Choose a time with {mentor.name} →
        </Link>
      )}
    </aside>
  );
}

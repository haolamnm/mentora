import Link from "next/link";
import { bookingHref, credentialText, type DiscoveryQuery, type MentorResult } from "@/lib/discovery-api";
import Highlight from "./Highlight";
import { levelText } from "./MentorResultCard";
import { MAX_POINTS } from "./RelevanceMeter";
import styles from "./discovery.module.css";

type Props = { mentor: MentorResult | null; query: DiscoveryQuery; canBook: boolean };

/** Public-safe profile built only from the stored profile returned by GET /api/mentors. */
export default function MentorProfilePanel({ mentor, query, canBook }: Props) {
  if (!mentor) {
    return (
      <aside className={styles.panel} aria-label="Mentor profile">
        <h2>Pick a mentor</h2>
        <p className={styles.placeholder}>Their profile and the reasons they match your search will appear here.</p>
      </aside>
    );
  }
  const { signals } = mentor.match;
  return (
    <aside className={styles.panel} aria-label={`${mentor.name} profile`} data-testid="mentor-profile">
      <h2>{mentor.name}</h2>
      <p>{mentor.bio ? <Highlight text={mentor.bio} terms={mentor.match.matched_terms} /> : "No biography yet."}</p>
      <dl className={styles.facts}>
        <dt>Courses</dt><dd>{mentor.courses.map(c => c.toUpperCase()).join(", ") || "None listed"}</dd>
        <dt>Subjects</dt><dd>{mentor.subjects.join(", ") || "None listed"}</dd>
        <dt>Level</dt><dd>{levelText(mentor.school_level)}</dd>
        <dt>Open times</dt><dd>{mentor.available_slots}</dd>
      </dl>

      <h3>Why this ranking: {mentor.match.score} of {MAX_POINTS} points</h3>
      <dl className={styles.legend}>
        <i className={styles.course} style={{ background: "var(--pen)" }} /><dt>Teaches your course</dt><dd>{signals.course_points}</dd>
        <i style={{ background: "#E6B800" }} /><dt>Words from your goal{mentor.match.matched_terms.length ? `: ${mentor.match.matched_terms.join(", ")}` : ""}</dt><dd>{signals.goal_points}</dd>
        <i style={{ background: "#4C9A6F" }} /><dt>Has open times</dt><dd>{signals.availability_points}</dd>
      </dl>
      <p className={styles.note}>{credentialText(mentor.match.credential_status)}. Points describe how well the profile fits your search, not how likely you are to pass.</p>

      {!canBook ? (
        <p className={styles.hint}>Only learner accounts can book sessions.</p>
      ) : mentor.available_slots === 0 ? (
        <>
          <button className={styles.primary} disabled>No open times right now</button>
          <p className={styles.hint}>This mentor has no future availability. Check back later or pick another mentor.</p>
        </>
      ) : (
        <Link className={`${styles.button} ${styles.primary}`} href={bookingHref(mentor, query)}>
          Choose a time with {mentor.name}
        </Link>
      )}
    </aside>
  );
}

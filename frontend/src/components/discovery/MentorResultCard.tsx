import type { MentorResult } from "@/lib/discovery-api";
import styles from "./discovery.module.css";

type Props = { mentor: MentorResult; selected: boolean; onSelect: (mentor: MentorResult) => void };

/** One stored mentor profile in the result list. Selecting it opens the profile panel. */
export default function MentorResultCard({ mentor, selected, onSelect }: Props) {
  const level = mentor.school_level ? mentor.school_level.replace("_", " ") : "Level not stated";
  return (
    <li>
      <article
        className={styles.card}
        aria-current={selected}
        aria-labelledby={`mentor-${mentor.user_id}`}
        tabIndex={0}
        data-testid="mentor-result"
        onClick={() => onSelect(mentor)}
        onKeyDown={event => {
          if (event.key === "Enter" || event.key === " ") { event.preventDefault(); onSelect(mentor); }
        }}
      >
        <div className={styles.cardhead}>
          <h3 id={`mentor-${mentor.user_id}`}>{mentor.name}</h3>
          <span className={styles.score} title={mentor.match.label}>{mentor.match.score} relevance pts</span>
        </div>
        <p>{mentor.bio || "This mentor has not written a biography yet."}</p>
        {mentor.courses.length > 0 && (
          <ul className={styles.tags} aria-label="Courses">
            {mentor.courses.map(course => <li key={course}>{course.toUpperCase()}</li>)}
          </ul>
        )}
        <div className={styles.meta}>
          <span>{level}</span>
          <span>{mentor.available_slots === 0 ? "No open slots" : `${mentor.available_slots} open slot${mentor.available_slots === 1 ? "" : "s"}`}</span>
          {mentor.match.matched_terms.length > 0 && <span>Matches: {mentor.match.matched_terms.join(", ")}</span>}
        </div>
      </article>
    </li>
  );
}

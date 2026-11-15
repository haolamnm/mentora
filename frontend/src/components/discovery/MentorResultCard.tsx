import type { MentorResult } from "@/lib/discovery-api";
import Highlight from "./Highlight";
import RelevanceMeter from "./RelevanceMeter";
import styles from "./discovery.module.css";

type Props = { mentor: MentorResult; selected: boolean; onSelect: (mentor: MentorResult) => void };

export const levelText = (level: string) => level === "high_school" ? "High school" : level === "university" ? "University" : "Level not given";

/** One stored mentor profile, drawn as an index card with its course codes as tabs. */
export default function MentorResultCard({ mentor, selected, onSelect }: Props) {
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
        {mentor.courses.length > 0 && (
          <ul className={styles.tabs} aria-label="Courses taught">
            {mentor.courses.slice(0, 4).map(course => <li key={course}>{course.toUpperCase()}</li>)}
            {mentor.courses.length > 4 && <li>+{mentor.courses.length - 4}</li>}
          </ul>
        )}
        <div className={styles.cardhead}>
          <div>
            <h3 id={`mentor-${mentor.user_id}`}>{mentor.name}</h3>
            <p>{mentor.bio ? <Highlight text={mentor.bio} terms={mentor.match.matched_terms} /> : "No biography yet."}</p>
          </div>
          <RelevanceMeter match={mentor.match} />
        </div>
        <div className={styles.meta}>
          <span>{levelText(mentor.school_level)}</span>
          {mentor.subjects.length > 0 && <span>{mentor.subjects.join(", ")}</span>}
          <span className={mentor.available_slots ? styles.open : undefined}>
            {mentor.available_slots === 0 ? "No open times" : `${mentor.available_slots} open time${mentor.available_slots === 1 ? "" : "s"}`}
          </span>
        </div>
      </article>
    </li>
  );
}

import type { MentorResult } from "@/lib/discovery-api";
import styles from "./discovery.module.css";

/** Total fit points (out of 100) with each signal drawn as a segment of the bar. */
export default function RelevanceMeter({ match }: { match: MentorResult["match"] }) {
  const { course_points, goal_points, availability_points } = match.signals;
  return (
    <div className={styles.meter} title={match.label}>
      <strong>{match.score}<small> / 100</small></strong>
      <small>fit points</small>
      <div className={styles.bar} aria-hidden="true">
        <i className={styles.goal} style={{ width: `${goal_points}%` }} />
        <i className={styles.course} style={{ width: `${course_points}%` }} />
        <i className={styles.slots} style={{ width: `${availability_points}%` }} />
      </div>
    </div>
  );
}

import type { MentorResult } from "@/lib/discovery-api";
import styles from "./discovery.module.css";

/** Max points from the stored-profile strategy: course 60 + goal 30 + availability 10. */
export const MAX_POINTS = 100;

export default function RelevanceMeter({ match }: { match: MentorResult["match"] }) {
  const { course_points, goal_points, availability_points } = match.signals;
  const pct = (value: number) => `${(value / MAX_POINTS) * 100}%`;
  return (
    <div className={styles.meter} title={match.label}>
      <strong>{match.score}<small> / {MAX_POINTS}</small></strong>
      <small>relevance points</small>
      <div className={styles.bar} aria-hidden="true">
        <i className={styles.course} style={{ width: pct(course_points) }} />
        <i className={styles.goal} style={{ width: pct(goal_points) }} />
        <i className={styles.slots} style={{ width: pct(availability_points) }} />
      </div>
    </div>
  );
}

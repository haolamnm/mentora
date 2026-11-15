import { credentialText, levelText, type MentorResult } from "@/lib/discovery-api";
import Highlight from "./Highlight";
import RelevanceMeter from "./RelevanceMeter";
import styles from "./discovery.module.css";

/** One stored mentor profile on a flashcard: who they are, and why Mentora put them here. */
export default function MentorCard({ mentor, hasNeed }: { mentor: MentorResult; hasNeed: boolean }) {
  const { matched_terms: terms, signals, max_points: max } = mentor.match;
  const firstName = mentor.name.replace(/\s*\(.*\)$/, "");
  return (
    <article className={styles.mentor} aria-labelledby={`mentor-${mentor.user_id}`} data-testid="mentor-card">
      <header className={styles.mentorHead}>
        <div>
          <h2 id={`mentor-${mentor.user_id}`}>{mentor.name}</h2>
          <p className={styles.mentorMeta}>
            {[levelText(mentor.school_level), ...mentor.subjects].join(", ")}
          </p>
        </div>
        <RelevanceMeter match={mentor.match} />
      </header>

      <p className={styles.bio}>{mentor.bio ? <Highlight text={mentor.bio} terms={terms} /> : "No biography yet."}</p>

      {mentor.courses.length > 0 && (
        <ul className={styles.courses} aria-label="Courses taught">
          {mentor.courses.map(course => <li key={course}>{course.toUpperCase()}</li>)}
        </ul>
      )}

      <section className={styles.why} aria-label={`Why ${firstName} is suggested`}>
        <h3>Why {firstName}</h3>
        <ul>
          {hasNeed && (
            <li>
              <span>{terms.length ? <>Talks about <strong>{terms.join(", ")}</strong>, from what you wrote</> : "Nothing in their profile matches what you wrote yet"}</span>
              <b>{signals.goal_points}/{max.goal}</b>
            </li>
          )}
          {max.course > 0 && (
            <li><span>{signals.course_points ? "Teaches the course you added" : "Does not list the course you added"}</span><b>{signals.course_points}/{max.course}</b></li>
          )}
          <li>
            <span className={mentor.available_slots ? styles.open : undefined}>
              {mentor.available_slots ? `${mentor.available_slots} open time${mentor.available_slots === 1 ? "" : "s"} coming up` : "No open times right now"}
            </span>
            <b>{signals.availability_points}/{max.availability}</b>
          </li>
        </ul>
        <p className={styles.note}>{credentialText(mentor.match.credential_status)}. Points show how well the profile fits what you wrote, not how likely you are to pass.</p>
      </section>
    </article>
  );
}

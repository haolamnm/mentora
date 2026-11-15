import { levelText, type MentorResult } from "@/lib/discovery-api";
import Avatar from "./Avatar";
import Highlight from "./Highlight";
import RelevanceMeter from "./RelevanceMeter";
import styles from "./discovery.module.css";

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;
const monthYear = (iso: string) => new Date(iso).toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "Asia/Ho_Chi_Minh" });

function Verification({ status }: { status: string }) {
  if (status === "approved") return <span className={`${styles.badge} ${styles.verified}`}>✓ Grades checked by Mentora</span>;
  if (status === "pending") return <span className={styles.badge}>Grade check in progress</span>;
  return <span className={styles.badge}>Grades not checked yet</span>;
}

/**
 * One mentor on a flashcard: who they are, what they have done on Mentora, and why
 * Mentora put them here. Self-reported text is labelled; the track record comes only
 * from stored completed sessions.
 */
export default function MentorCard({ mentor, hasNeed }: { mentor: MentorResult; hasNeed: boolean }) {
  const { matched_terms: terms, signals, max_points: max } = mentor.match;
  const record = mentor.track_record;
  const firstName = mentor.name.replace(/\s*\(.*\)$/, "");
  const facts = [levelText(mentor.school_level), ...mentor.subjects].join(", ");

  return (
    <article className={styles.mentor} aria-labelledby={`mentor-${mentor.user_id}`} data-testid="mentor-card">
      <header className={styles.mentorHead}>
        <Avatar id={mentor.user_id} name={mentor.name} url={mentor.avatar_url} />
        <div className={styles.identity}>
          <h2 id={`mentor-${mentor.user_id}`}>{mentor.name}</h2>
          {mentor.headline && <p className={styles.headline}>{mentor.headline}</p>}
          <p className={styles.mentorMeta}>
            <Verification status={mentor.match.credential_status} />
            <span>{facts}</span>
            {mentor.languages.length > 0 && <span>Teaches in {mentor.languages.join(", ")}</span>}
          </p>
        </div>
        <RelevanceMeter match={mentor.match} />
      </header>

      <section className={styles.record} aria-label="Track record on Mentora" data-testid="track-record">
        {record.sessions_completed > 0 ? (
          <dl className={styles.stats}>
            <div><dt>Sessions completed</dt><dd>{record.sessions_completed}</dd></div>
            <div><dt>Learners helped</dt><dd>{record.learners_helped}</dd></div>
            <div><dt>Hours taught</dt><dd>{record.hours_taught}</dd></div>
            <div><dt>Booked in the last 30 days</dt><dd>{record.bookings_last_30_days}</dd></div>
          </dl>
        ) : (
          <p className={styles.newMentor}>
            <strong>New on Mentora.</strong> No completed sessions yet
            {record.bookings_last_30_days > 0 ? `, ${plural(record.bookings_last_30_days, "booking")} in the last 30 days.` : "."}
          </p>
        )}
        <p className={styles.recordFoot}>
          {record.returning_learners > 0 && <span>{plural(record.returning_learners, "learner")} came back for another session</span>}
          <span>Mentor since {monthYear(mentor.member_since)}</span>
          <span>No reviews yet. Learners rate clarity, patience and punctuality after a completed session.</span>
        </p>
      </section>

      <div className={styles.about}>
        <section>
          <h3>About</h3>
          <p className={styles.bio}>{mentor.bio ? <Highlight text={mentor.bio} terms={terms} /> : "No biography yet."}</p>
        </section>
        {mentor.experience && (
          <section>
            <h3>Experience <span className={styles.byline}>in {firstName}&rsquo;s words</span></h3>
            <p><Highlight text={mentor.experience} terms={terms} /></p>
          </section>
        )}
        {mentor.courses.length > 0 && (
          <ul className={styles.courses} aria-label="Courses taught">
            {mentor.courses.map(course => <li key={course}>{course.toUpperCase()}</li>)}
          </ul>
        )}
      </div>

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
              {mentor.available_slots ? `${plural(mentor.available_slots, "open time")} coming up` : "No open times right now"}
            </span>
            <b>{signals.availability_points}/{max.availability}</b>
          </li>
        </ul>
        <p className={styles.note}>Points show how well the profile fits what you wrote, not how likely you are to pass. Profile text is written by the mentor.</p>
      </section>
    </article>
  );
}

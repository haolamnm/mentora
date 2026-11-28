"use client";

/**
 * Mentor profile page (UC-02/UC-06): stored profile, real credentials and reviews.
 * Every value comes from the API; empty details show as "not added yet".
 */
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import ConnectAction from "@/components/connections/ConnectAction";
import Avatar from "@/components/discovery/Avatar";
import TrustLadder, { TrustBadge } from "@/components/trust/TrustLadder";
import styles from "@/components/feed/feed.module.css";
import { acceptedMentorIds, connectionWith } from "@/lib/connection-api";
import { levelText } from "@/lib/discovery-api";
import { CRITERIA, getReputation, type Reputation } from "@/lib/review-api";
import { grotesk } from "@/lib/fonts";
import { findMentor } from "@/lib/mentor-lookup";
import { toMentorView, type MentorView } from "@/lib/mentor-preview";
import { loadSession, loginHref, type SessionUser } from "@/lib/session";
import { useConnections } from "@/lib/use-connections";

export default function MentorProfilePage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [mentor, setMentor] = useState<MentorView | null>(null);
  const [reputation, setReputation] = useState<Reputation | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "missing" | "error">("loading");
  const [error, setError] = useState("");
  const connections = useConnections(user?.role === "learner" ? user.id : null);

  async function load() {
    setStatus("loading"); setError("");
    try {
      const session = await loadSession();
      if (!session.user) { router.replace(loginHref(`/mentors/${id}`, session.expired ? "expired" : "signin")); return; }
      setUser(session.user);
      const found = await findMentor(id);
      if (!found) { setStatus("missing"); return; }
      setMentor(toMentorView(found));
      // Reviews are optional context: a failed lookup shows "no reviews", not an error page.
      const rep = await getReputation(id).catch(() => null);
      setReputation(rep);
      setStatus("ready");
    } catch (e) {
      setError((e as Error).message); setStatus("error");
    }
  }

  useEffect(() => { void Promise.resolve().then(load); }, [id]); // eslint-disable-line react-hooks/exhaustive-deps

  if (status === "loading") return <div className={`${styles.page} ${grotesk.className}`}><div className={styles.profileGrid} aria-busy="true" aria-label="Loading profile"><div className={styles.skeleton} style={{ height: 420 }} /></div></div>;
  if (status === "error") return <div className={`${styles.page} ${grotesk.className}`}><div role="alert" className={styles.error}><span>{error}</span><button onClick={() => void load()}>Try again</button></div></div>;
  if (status === "missing" || !mentor || !user) {
    return (
      <div className={`${styles.page} ${grotesk.className}`}>
        <div className={styles.empty} data-testid="profile-missing">
          <h2>This profile is not available</h2>
          <p>The mentor may have hidden their profile, or the link is wrong.</p>
          <Link className={styles.primaryLink} href="/discover">Find another mentor</Link>
        </div>
      </div>
    );
  }

  const record = mentor.track_record;
  const isLearner = user.role === "learner";
  const connection = connectionWith(connections.items, mentor.user_id);
  // Booking (and open times) only after the mentor accepted this learner (spec 008).
  const canBook = isLearner && acceptedMentorIds(connections.items).has(mentor.user_id);

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.profileGrid}>
        <main>
          <section className={styles.profileTop} aria-labelledby="profile-name" data-testid="mentor-profile-page">
            <div className={styles.profileCover} aria-hidden="true" />
            <div className={styles.profileIntro}>
              <Avatar id={mentor.user_id} name={mentor.name} url={mentor.avatar_url} size={128} />
              <h1 id="profile-name">{mentor.name}</h1>
              <p className={styles.profileHeadline}>{mentor.headline || "Mentor profile"}</p>
              <p className={styles.profileMeta}>
                <span>{levelText(mentor.school_level)}</span>
                {mentor.subjects.length > 0 && <span>{mentor.subjects.join(", ")}</span>}
                {mentor.languages.length > 0 && <span>Teaches in {mentor.languages.join(", ")}</span>}
              </p>
              <div style={{ marginTop: 10 }}><TrustBadge credential_status={mentor.match.credential_status} review_count={reputation?.review_count} overall={reputation?.overall} /></div>
              <div className={styles.profileActions}>
                {isLearner && <ConnectAction
                  mentor={{ id: mentor.user_id, name: mentor.name, avatar_url: mentor.avatar_url ?? null }}
                  connection={connection} message="" course={mentor.courses[0] ?? ""}
                  onChange={next => connections.setItems(list => [next, ...list.filter(c => c.mentor.id !== next.mentor.id)])}
                  className={styles.primaryLink} bookHref={`/booking?mentor=${encodeURIComponent(mentor.user_id)}`} />}
                <Link className={styles.secondaryLink} href="/discover">Back to suggestions</Link>
              </div>
            </div>
          </section>

          <section className={styles.block} aria-labelledby="record-heading" data-testid="profile-record">
            <h2 id="record-heading">On Mentora</h2>
            <dl className={styles.statRow}>
              <div><dt>Sessions completed</dt><dd>{record.sessions_completed}</dd></div>
              <div><dt>Learners helped</dt><dd>{record.learners_helped}</dd></div>
              <div><dt>Came back for more</dt><dd>{record.returning_learners}</dd></div>
              <div><dt>Hours taught</dt><dd>{record.hours_taught}</dd></div>
              <div><dt>Booked in 30 days</dt><dd>{record.bookings_last_30_days}</dd></div>
            </dl>
          </section>

          <TrustLadder credential_status={mentor.match.credential_status} review_count={reputation?.review_count} overall={reputation?.overall} />

          <section className={styles.block} aria-labelledby="about-heading">
            <h2 id="about-heading">About</h2>
            <p>{mentor.bio || "No biography yet."}</p>
          </section>

          <section className={styles.block} aria-labelledby="experience-heading">
            <h2 id="experience-heading">Experience</h2>
            <p className={styles.muted}>In {mentor.name.replace(/\s*\(.*\)$/, "")}&rsquo;s own words. Grades are not checked unless the trust level says so.</p>
            <p>{mentor.experience || "Not added yet."}</p>
          </section>

          <section className={styles.block} aria-labelledby="courses-heading">
            <h2 id="courses-heading">Can help with</h2>
            <ul className={styles.chips}>
              {[...mentor.courses.map(c => c.toUpperCase()), ...mentor.subjects].map(item => <li key={item}>{item}</li>)}
            </ul>
          </section>

          <section className={styles.block} aria-labelledby="reviews-heading">
            <h2 id="reviews-heading">Reviews</h2>
            {reputation && reputation.review_count > 0 ? (
              <dl className={styles.statRow} data-testid="profile-reviews">
                <div><dt>Overall ({reputation.review_count})</dt><dd>{reputation.overall.toFixed(1)}</dd></div>
                {CRITERIA.map(c => <div key={c.key}><dt>{c.label}</dt><dd>{reputation[c.key].toFixed(1)}</dd></div>)}
              </dl>
            ) : <p className={styles.muted}>No reviews yet. After a completed session, learners rate clarity, patience and punctuality.</p>}
          </section>

        </main>

        <aside className={styles.right} aria-label="Booking">
          <section className={styles.sideCard}>
            <h2>Open times</h2>
            {isLearner && !canBook ? (
              <p className={styles.muted} data-testid="times-locked">{connection?.status === "pending" ? "You asked to connect. Open times appear once they accept." : "Mentors share open times with learners they have accepted. Ask to connect first."}</p>
            ) : <>
              <p className={styles.bigNumber}>{mentor.available_slots}</p>
              <p className={styles.muted}>{mentor.available_slots ? "upcoming hours you can book" : "No open times right now. Check back later."}</p>
              {canBook && mentor.available_slots > 0 && <Link className={styles.primaryLink} href={`/booking?mentor=${encodeURIComponent(mentor.user_id)}`}>Choose a time</Link>}
              {!isLearner && <p className={styles.muted}>Only learner accounts can book.</p>}
            </>}
          </section>
        </aside>
      </div>
    </div>
  );
}

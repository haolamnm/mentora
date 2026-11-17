"use client";

/**
 * Mentor profile page (specs/004-social-feed US4): a professional-network style profile.
 * Data: GET /api/mentors/{id} when S4-06 adds it; until then the published profile is
 * found through GET /api/mentors. Fields the API lacks are labelled "Sample"
 * (src/lib/mentor-preview.ts); the activity list is sample until the feed API exists.
 */
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import PostCard from "@/components/feed/PostCard";
import styles from "@/components/feed/feed.module.css";
import { ApiError, api } from "@/lib/api";
import { EMPTY_QUERY, credentialText, levelText, searchMentors, type MentorResult } from "@/lib/discovery-api";
import { getFeed, type Author, type Post } from "@/lib/feed-api";
import { grotesk } from "@/lib/fonts";
import { toMentorView, type MentorView } from "@/lib/mentor-preview";
import { loadSession, loginHref, type SessionUser } from "@/lib/session";

async function findMentor(id: string): Promise<MentorResult | null> {
  try {
    return await api<MentorResult>(`/mentors/${encodeURIComponent(id)}`);
  } catch (error) {
    if (!(error instanceof ApiError) || (error.status !== 404 && error.status !== 405)) throw error;
  }
  // S4-06 public profile endpoint not on main yet: look the published profile up in search.
  for (let offset = 0; offset < 500; offset += 50) {
    const page = await searchMentors(EMPTY_QUERY, offset, 50);
    const found = page.items.find(item => item.user_id === id);
    if (found || offset + 50 >= page.total) return found ?? null;
  }
  return null;
}

const Sample = () => <span className={styles.sample} title="Sample data: the profile service does not return this yet">Sample</span>;

export default function MentorProfilePage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [mentor, setMentor] = useState<MentorView | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [sampleFeed, setSampleFeed] = useState(false);
  const [status, setStatus] = useState<"loading" | "ready" | "missing" | "error">("loading");
  const [error, setError] = useState("");

  async function load() {
    setStatus("loading"); setError("");
    try {
      const session = await loadSession();
      if (!session.user) { router.replace(loginHref(`/mentors/${id}`, session.expired ? "expired" : "signin")); return; }
      setUser(session.user);
      const found = await findMentor(id);
      if (!found) { setStatus("missing"); return; }
      setMentor(toMentorView(found));
      const feed = await getFeed({ author: id });
      setPosts(feed.items); setSampleFeed(feed.sample);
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
  const canBook = user.role === "learner";
  const me: Author = { id: user.id, name: user.name, role: user.role === "mentor" ? "mentor" : "learner", headline: "", avatar_url: null };

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.profileGrid}>
        <main>
          <section className={styles.profileTop} aria-labelledby="profile-name" data-testid="mentor-profile-page">
            <div className={styles.profileCover} aria-hidden="true" />
            <div className={styles.profileIntro}>
              <Avatar id={mentor.user_id} name={mentor.name} url={mentor.avatar_url} size={128} />
              <h1 id="profile-name">{mentor.name}</h1>
              <p className={styles.profileHeadline}>{mentor.headline} {mentor.sample.profile && <Sample />}</p>
              <p className={styles.profileMeta}>
                <span>{levelText(mentor.school_level)}</span>
                {mentor.subjects.length > 0 && <span>{mentor.subjects.join(", ")}</span>}
                {mentor.languages.length > 0 && <span>Teaches in {mentor.languages.join(", ")}</span>}
              </p>
              <p className={styles.badgeLine}>{credentialText(mentor.match.credential_status)}</p>
              <div className={styles.profileActions}>
                {canBook && mentor.available_slots > 0 && <Link className={styles.primaryLink} href={`/booking?mentor=${encodeURIComponent(mentor.user_id)}`}>Book a time</Link>}
                <Link className={styles.secondaryLink} href="/discover">Back to suggestions</Link>
              </div>
            </div>
          </section>

          <section className={styles.block} aria-labelledby="record-heading" data-testid="profile-record">
            <h2 id="record-heading">On Mentora {mentor.sample.record && <Sample />}</h2>
            <dl className={styles.statRow}>
              <div><dt>Sessions completed</dt><dd>{record.sessions_completed}</dd></div>
              <div><dt>Learners helped</dt><dd>{record.learners_helped}</dd></div>
              <div><dt>Came back for more</dt><dd>{record.returning_learners}</dd></div>
              <div><dt>Hours taught</dt><dd>{record.hours_taught}</dd></div>
              <div><dt>Booked in 30 days</dt><dd>{record.bookings_last_30_days}</dd></div>
            </dl>
          </section>

          <section className={styles.block} aria-labelledby="about-heading">
            <h2 id="about-heading">About</h2>
            <p>{mentor.bio || "No biography yet."}</p>
          </section>

          <section className={styles.block} aria-labelledby="experience-heading">
            <h2 id="experience-heading">Experience {mentor.sample.profile && <Sample />}</h2>
            <p className={styles.muted}>In {mentor.name.replace(/\s*\(.*\)$/, "")}&rsquo;s own words. Grades are not checked unless the badge above says so.</p>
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
            <p className={styles.muted}>No reviews yet. After a completed session, learners rate clarity, patience and punctuality.</p>
          </section>

          <section className={styles.block} aria-labelledby="activity-heading">
            <h2 id="activity-heading">Activity {sampleFeed && <Sample />}</h2>
            {posts.length === 0 ? <p className={styles.muted}>No posts yet.</p> : posts.map(item => (
              <PostCard key={item.id} post={item} sample={sampleFeed} me={me} canBook={canBook}
                onChange={next => setPosts(list => list.map(p => p.id === next.id ? next : p))}
                onDelete={gone => setPosts(list => list.filter(p => p.id !== gone.id))} />
            ))}
          </section>
        </main>

        <aside className={styles.right} aria-label="Booking">
          <section className={styles.sideCard}>
            <h2>Open times</h2>
            <p className={styles.bigNumber}>{mentor.available_slots}</p>
            <p className={styles.muted}>{mentor.available_slots ? "upcoming hours you can book" : "No open times right now. Check back later."}</p>
            {canBook && mentor.available_slots > 0 && <Link className={styles.primaryLink} href={`/booking?mentor=${encodeURIComponent(mentor.user_id)}`}>Choose a time</Link>}
            {!canBook && <p className={styles.muted}>Only learner accounts can book.</p>}
          </section>
        </aside>
      </div>
    </div>
  );
}

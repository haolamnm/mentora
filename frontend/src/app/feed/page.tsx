"use client";

/**
 * Study feed (specs/004-social-feed). Three columns like a professional network:
 * the viewer (left), the community feed (centre) and mentors to ask (right).
 * The viewer and mentors are real API data; the feed is labelled sample data until
 * the feed API in contracts/feed-api.md exists.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import Composer from "@/components/feed/Composer";
import PostCard from "@/components/feed/PostCard";
import styles from "@/components/feed/feed.module.css";
import { acceptedMentorIds } from "@/lib/connection-api";
import { EMPTY_QUERY, searchMentors } from "@/lib/discovery-api";
import { createPost, getFeed, type Author, type Post, type PostInput } from "@/lib/feed-api";
import { grotesk } from "@/lib/fonts";
import { toMentorView, type MentorView } from "@/lib/mentor-preview";
import { loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";
import { useConnections } from "@/lib/use-connections";

export default function FeedPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [sample, setSample] = useState(false);
  const [mentors, setMentors] = useState<MentorView[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");
  const connections = useConnections(user?.role === "learner" ? user.id : null);
  const connected = acceptedMentorIds(connections.items);

  async function load() {
    setStatus("loading"); setError("");
    try {
      const session = await loadSession();
      if (!session.user) { router.replace(loginHref("/feed", session.expired ? "expired" : "signin")); return; }
      if (needsOnboarding(session.user)) { router.replace("/onboarding?next=%2Ffeed"); return; }
      setUser(session.user);
      const [feed, found] = await Promise.all([getFeed(), searchMentors(EMPTY_QUERY, 0, 4)]);
      setPosts(feed.items); setSample(feed.sample);
      setMentors(found.items.map(toMentorView));
      setStatus("ready");
    } catch (e) {
      setError((e as Error).message); setStatus("error");
    }
  }

  useEffect(() => { void Promise.resolve().then(load); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const me: Author | null = user && { id: user.id, name: user.name, role: user.role === "mentor" ? "mentor" : "learner", headline: "", avatar_url: null };

  async function post(input: PostInput) {
    if (!me) return;
    const created = await createPost(input, me, sample);
    setPosts(previous => [created, ...previous]);
  }

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      {status === "error" && (
        <div role="alert" className={styles.error}><span>{error || "The feed is unavailable."}</span><button onClick={() => void load()}>Try again</button></div>
      )}
      {status === "loading" && <div className={styles.columns} aria-busy="true" aria-label="Loading the feed"><div className={styles.skeleton} /><div className={styles.skeleton} /><div className={styles.skeleton} /></div>}

      {status === "ready" && user && me && (
        <div className={styles.columns}>
          <aside className={styles.left} aria-label="Your profile">
            <section className={styles.meCard}>
              <div className={styles.cover} aria-hidden="true" />
              <div className={styles.meBody}>
                <Avatar id={user.id} name={user.name} url={null} size={72} />
                <h2>{user.name}</h2>
                <p>{user.role === "mentor" ? "Mentor" : "Learner"} on Mentora</p>
              </div>
              <nav className={styles.meLinks} aria-label="Your shortcuts">
                <Link href="/discover">Find a mentor</Link>
                <Link href="/booking">My sessions</Link>
                <Link href="/learn">Study room</Link>
                {user.role === "mentor" && <Link href={`/mentors/${user.id}`}>My public profile</Link>}
              </nav>
            </section>
          </aside>

          <main className={styles.center} aria-label="Study feed">
            {sample && (
              <p className={styles.sampleBanner} data-testid="sample-feed">
                <strong>Sample feed.</strong> The feed service is not built yet, so these posts are examples and anything you post, mark or reply is not saved.
              </p>
            )}
            <Composer me={me} onPost={post} />
            {posts.length === 0 ? (
              <div className={styles.empty}><h2>No posts yet</h2><p>Be the first to ask a question or share a tip.</p></div>
            ) : posts.map(item => (
              <PostCard key={item.id} post={item} sample={sample} me={me} canBook={user.role === "learner" && connected.has(item.author.id)}
                onChange={next => setPosts(list => list.map(p => p.id === next.id ? next : p))}
                onDelete={gone => setPosts(list => list.filter(p => p.id !== gone.id))} />
            ))}
          </main>

          <aside className={styles.right} aria-label="Mentors you could ask">
            <section className={styles.sideCard}>
              <h2>Mentors you could ask</h2>
              {mentors.length === 0 ? <p className={styles.muted}>No published mentors yet.</p> : (
                <ul className={styles.people}>
                  {mentors.map(mentor => (
                    <li key={mentor.user_id}>
                      <Avatar id={mentor.user_id} name={mentor.name} url={mentor.avatar_url} size={44} />
                      <div>
                        <Link href={`/mentors/${mentor.user_id}`}><strong>{mentor.name}</strong></Link>
                        <small>{mentor.headline}{mentor.sample.profile ? " (sample)" : ""}</small>
                        <small>{mentor.available_slots ? `${mentor.available_slots} open times` : "No open times"}</small>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
              <Link className={styles.sideLink} href="/discover">Find the right mentor for you</Link>
            </section>
          </aside>
        </div>
      )}
    </div>
  );
}

"use client";

/**
 * Study feed (specs/011-social-feed). Three columns like a professional network:
 * the viewer (left), the community feed (centre) and mentors to ask (right).
 * Everything shown is API data. When the feed cannot be read, an unavailable
 * state is shown; no posts are invented.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import ConnectAction from "@/components/connections/ConnectAction";
import Avatar from "@/components/discovery/Avatar";
import Composer from "@/components/feed/Composer";
import PostCard from "@/components/feed/PostCard";
import styles from "@/components/feed/feed.module.css";
import { acceptedMentorIds, connectionWith, type Connection } from "@/lib/connection-api";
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
  const [mentors, setMentors] = useState<MentorView[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");
  const [feedError, setFeedError] = useState("");
  const [older, setOlder] = useState<string | null>(null);
  const [loadingOlder, setLoadingOlder] = useState(false);
  const [olderError, setOlderError] = useState("");
  const connections = useConnections(user?.id);
  const connected = acceptedMentorIds(connections.items);

  async function load() {
    setStatus("loading"); setError(""); setFeedError("");
    try {
      const session = await loadSession();
      if (!session.user) { router.replace(loginHref("/feed", session.expired ? "expired" : "signin")); return; }
      if (needsOnboarding(session.user)) { router.replace("/onboarding?next=%2Ffeed"); return; }
      setUser(session.user);
      const found = await searchMentors(EMPTY_QUERY, 0, 4);
      setMentors(found.items.map(toMentorView));
      try {
        const feed = await getFeed();
        setPosts(feed.items);
        setOlder(feed.next_before);
      } catch {
        // The rest of the page (identity, network, mentors) still works.
        setFeedError("The study feed service is not available yet.");
      }
      setStatus("ready");
    } catch (e) {
      setError((e as Error).message); setStatus("error");
    }
  }

  useEffect(() => { void Promise.resolve().then(load); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const me: Author | null = user && { id: user.id, name: user.name, role: user.role, headline: "", avatar_url: null };

  async function loadOlder() {
    if (!older) return;
    setLoadingOlder(true); setOlderError("");
    try {
      const feed = await getFeed({ before: older });
      setPosts(list => [...list, ...feed.items.filter(p => !list.some(q => q.id === p.id))]);
      setOlder(feed.next_before);
    } catch (e) {
      setOlderError((e as Error).message);
    } finally {
      setLoadingOlder(false);
    }
  }

  const learner = user?.role === "learner";
  const upsert = (next: Connection) => connections.setItems(list => [next, ...list.filter(c => c.id !== next.id && c.mentor.id !== next.mentor.id)]);
  const network = connections.items.filter(c => c.status === "accepted");
  const waiting = connections.items.filter(c => c.status === "pending");
  const connectTo = (mentor: { id: string; name: string; avatar_url: string | null }, course: string, className: string, short = false) => (
    <ConnectAction mentor={mentor} connection={connectionWith(connections.items, mentor.id)}
      message="" course={course} onChange={upsert} className={className} short={short} />
  );

  async function post(input: PostInput) {
    if (!me) return;
    const created = await createPost(input);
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
                <p>{user.role === "mentor" ? "Mentor" : user.role === "admin" ? "Administrator" : "Learner"} on Mentora</p>
              </div>
              <Link className={styles.netStats} href="/connections" data-testid="feed-network">
                <span><b>{network.length}</b> connection{network.length === 1 ? "" : "s"}</span>
                <span><b>{waiting.length}</b> {learner ? "waiting for reply" : "new request" + (waiting.length === 1 ? "" : "s")}</span>
              </Link>
              {network.length > 0 && (
                <ul className={styles.netFaces} aria-label="Your network">
                  {network.slice(0, 5).map(c => { const o = learner ? c.mentor : c.learner; return <li key={c.id} title={o.name}><Avatar id={o.id} name={o.name} url={o.avatar_url} size={32} /></li>; })}
                </ul>
              )}
              <nav className={styles.meLinks} aria-label="Your shortcuts">
                <Link href="/connections">My network</Link>
                {learner && <Link href="/discover">Find a mentor</Link>}
                <Link href="/learn">Sessions</Link>
                {user.role === "mentor" && <Link href={`/mentors/${user.id}`}>My public profile</Link>}
              </nav>
            </section>
          </aside>

          <main className={styles.center} aria-label="Study feed">
            <h1 className="sr-only">Study feed</h1>
            {feedError ? (
              <div role="alert" className={styles.error}>
                <span>{feedError}</span>
                <button onClick={() => void load()}>Try again</button>
              </div>
            ) : (
              <>
                <Composer me={me} onPost={post} />
                {posts.length === 0 ? (
                  <div className={styles.empty}><h2>No posts yet</h2><p>Be the first to ask a question or share a tip.</p></div>
                ) : posts.map(item => (
              <PostCard key={item.id} post={item} me={me} canBook={user.role === "learner" && connected.has(item.author.id)}
                connect={learner && item.author.role === "mentor" ? connectTo({ id: item.author.id, name: item.author.name, avatar_url: item.author.avatar_url }, item.tags[0] ?? "", styles.bookButton) : undefined}
                onChange={next => setPosts(list => list.map(p => p.id === next.id ? next : p))}
                onDelete={gone => setPosts(list => list.filter(p => p.id !== gone.id))} />
                ))}
                {olderError && <p role="alert" className={styles.inlineError}>{olderError}</p>}
                {older && <button type="button" className={styles.older} disabled={loadingOlder} onClick={() => void loadOlder()}>{loadingOlder ? "Loading…" : "Show older posts"}</button>}
              </>
            )}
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
                        <small>{mentor.headline || "Profile not filled in yet"}</small>
                        <small>{mentor.available_slots ? `${mentor.available_slots} open times` : "No open times"}</small>
                        {learner && <div className={styles.miniConnect}>{connectTo({ id: mentor.user_id, name: mentor.name, avatar_url: mentor.avatar_url ?? null }, mentor.courses[0] ?? "", styles.connectPill, true)}</div>}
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

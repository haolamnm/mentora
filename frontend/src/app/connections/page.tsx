"use client";

/**
 * My network (specs/008-mentor-connections; Tri's review 17 Nov: "make it feel like a
 * professional network, not an isolated page"). Left: what is in your network. Right:
 * invitations first, then the people you are connected with as cards, then mentors you
 * could ask (learners). A learner asks a mentor to connect; the mentor accepts or
 * declines; only accepted learners can book. UI only: until the server has
 * /api/connections the requests are sample data kept in this browser (labelled).
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import ConnectAction from "@/components/connections/ConnectAction";
import Avatar from "@/components/discovery/Avatar";
import StudySkeleton from "@/components/StudySkeleton";
import { timeAgo } from "@/components/feed/PostCard";
import { STATUS_TEXT, bookingHrefFor, connectionWith, removeConnection, respondToConnection, type Connection } from "@/lib/connection-api";
import { EMPTY_QUERY, searchMentors } from "@/lib/discovery-api";
import { grotesk } from "@/lib/fonts";
import { toMentorView, type MentorView } from "@/lib/mentor-preview";
import { loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";
import { useConnections } from "@/lib/use-connections";
import styles from "./connections.module.css";

const first = (name: string) => name.replace(/\s*\(.*\)$/, "").split(" ")[0];

export default function ConnectionsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [suggested, setSuggested] = useState<MentorView[]>([]);
  const { items, setItems, sample, loaded, error: loadError, reload } = useConnections(user?.id);

  useEffect(() => {
    let alive = true;
    loadSession().then(async session => {
      if (!alive) return;
      if (!session.user) { router.replace(loginHref("/connections", session.expired ? "expired" : "signin")); return; }
      if (needsOnboarding(session.user)) { router.replace("/onboarding?next=%2Fconnections"); return; }
      setUser(session.user);
      if (session.user.role === "learner") {
        // Suggestions are optional: a failed search leaves the section out, not the page.
        const found = await searchMentors(EMPTY_QUERY, 0, 9).catch(() => null);
        if (alive && found) setSuggested(found.items.map(toMentorView));
      }
    }).catch(e => setError((e as Error).message));
    return () => { alive = false; };
  }, [router]);

  async function act(connection: Connection, work: () => Promise<Connection | null>, message: string) {
    setBusy(connection.id); setError(""); setNotice("");
    try {
      const next = await work();
      setItems(list => next ? list.map(c => (c.id === next.id ? next : c)) : list.filter(c => c.id !== connection.id));
      setNotice(message);
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(""); }
  }

  if (!user || !loaded) {
    return (
      <div className={`${styles.page} ${grotesk.className}`}>
        {error
          ? <div role="alert" className={styles.error}><span>{error}</span></div>
          : <StudySkeleton variant="split" rows={3} label="Loading your network…" />}
      </div>
    );
  }

  const isMentor = user.role === "mentor";
  const pending = items.filter(c => c.status === "pending");
  const accepted = items.filter(c => c.status === "accepted");
  const declined = items.filter(c => c.status === "declined");
  const me = { id: user.id, name: user.name, avatar_url: null };
  const others = suggested.filter(m => !connectionWith(items, m.user_id)).sort((a, b) => b.available_slots - a.available_slots).slice(0, 6);
  const upsert = (next: Connection) => setItems(list => [next, ...list.filter(c => c.id !== next.id && c.mentor.id !== next.mentor.id)]);

  const summary = isMentor
    ? [{ href: "#invitations", label: "Invitations", n: pending.length }, { href: "#people", label: "Your learners", n: accepted.length }]
    : [{ href: "#people", label: "Your mentors", n: accepted.length }, { href: "#waiting", label: "Waiting for reply", n: pending.length }, { href: "#suggested", label: "Mentors to know", n: others.length }];

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.layout}>
        <aside className={styles.side} aria-label="Your network">
          <section className={styles.sideCard}>
            <div className={styles.sideCover} aria-hidden="true" />
            <div className={styles.sideMe}>
              <Avatar id={user.id} name={user.name} url={null} size={64} />
              <strong>{user.name}</strong>
              <span>{isMentor ? "Mentor" : "Learner"} · {accepted.length} connection{accepted.length === 1 ? "" : "s"}</span>
            </div>
            <nav aria-label="Manage my network">
              <ul className={styles.sideList}>
                {summary.map(s => <li key={s.href}><a href={s.href}>{s.label}<b>{s.n}</b></a></li>)}
              </ul>
            </nav>
            <div className={styles.sideLinks}>
              <Link href="/feed">Feed</Link>
              {isMentor ? <Link href="/booking">Your open times</Link> : <Link href="/discover">Find a mentor</Link>}
            </div>
          </section>
        </aside>

        <div className={styles.main}>
          <header className={styles.heading}>
            <h1>My network</h1>
            <p>{isMentor
              ? "Learners ask to connect with what they need. Accept and they can see your open times and book."
              : "Mentors share open times with learners they accept. Ask to connect, and book once they say yes."}</p>
            {sample && <p className={styles.sampleNote}><span className={styles.sample} title="The connections service is not on the server yet">Sample</span> Saved on this device only until the connections service is ready. Switch demo accounts in this browser to try both sides.</p>}
          </header>

          <div aria-live="polite">
            {(error || loadError) && <div role="alert" className={styles.error}><span>{error || loadError}</span><button onClick={() => void reload()}>Try again</button></div>}
            {notice && <div role="status" className={styles.success}>{notice}</div>}
          </div>

          {isMentor && (
            <section id="invitations" aria-labelledby="incoming" className={styles.card}>
              <h2 id="incoming">Invitations <span className={styles.count}>{pending.length}</span></h2>
              {pending.length === 0 ? <p className={styles.empty}>No new requests. Learners who ask to connect from Find a mentor or the feed appear here.</p> : (
                <ul className={styles.list}>
                  {pending.map(c => (
                    <li key={c.id} className={styles.request} data-testid="incoming-request">
                      <Avatar id={c.learner.id} name={c.learner.name} url={c.learner.avatar_url} size={56} />
                      <div className={styles.who}>
                        <h3>{c.learner.name}</h3>
                        <p className={styles.meta}>{c.course && <span>For {c.course.toUpperCase()}</span>}<span>Asked {timeAgo(c.created_at)}</span></p>
                        {c.message ? <blockquote className={styles.need}>{c.message}</blockquote> : <p className={styles.muted}>No details given.</p>}
                      </div>
                      <div className={styles.actions}>
                        <button className={styles.secondary} disabled={busy === c.id}
                          onClick={() => void act(c, () => respondToConnection(c, false), `Declined ${c.learner.name}.`)}>Decline</button>
                        <button className={styles.primary} disabled={busy === c.id}
                          onClick={() => void act(c, () => respondToConnection(c, true), `${c.learner.name} can now see your open times and book.`)}>Accept</button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          )}

          <section id="people" aria-labelledby="people-title" className={styles.card}>
            <h2 id="people-title">{isMentor ? "Your learners" : "Your mentors"} <span className={styles.count}>{accepted.length}</span></h2>
            {accepted.length === 0 ? (
              <p className={styles.empty}>{isMentor ? "Learners you accept appear here." : "Mentors who accept you appear here, ready to book."}
                {!isMentor && <> <a href="#suggested">See mentors to know</a></>}</p>
            ) : (
              <ul className={styles.people}>
                {accepted.map(c => {
                  const other = isMentor ? c.learner : c.mentor;
                  return (
                    <li key={c.id} className={styles.person} data-testid={isMentor ? "connected-learner" : "my-request"} data-state={c.status}>
                      <div className={styles.personCover} aria-hidden="true" />
                      <Avatar id={other.id} name={other.name} url={other.avatar_url} size={72} />
                      <h3>{isMentor ? other.name : <Link href={`/mentors/${encodeURIComponent(other.id)}`}>{other.name}</Link>}</h3>
                      <p className={styles.personNeed}>{c.message || (c.course ? c.course.toUpperCase() : "Connected")}</p>
                      <p className={styles.since}>Connected {timeAgo(c.responded_at ?? c.created_at)}</p>
                      <div className={styles.personActions}>
                        {isMentor ? <Link className={styles.secondaryLink} href="/booking">Open times</Link>
                          : <Link className={styles.primaryLink} href={bookingHrefFor(c)}>Book a time</Link>}
                        <button className={styles.textButton} disabled={busy === c.id} aria-label={`Remove ${other.name}`}
                          onClick={() => void act(c, async () => { await removeConnection(c); return null; },
                            isMentor ? `${first(other.name)} can no longer book new sessions with you. Booked sessions stay.` : `Removed ${other.name}.`)}>Remove</button>
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          {!isMentor && (pending.length > 0 || declined.length > 0) && (
            <section id="waiting" aria-labelledby="waiting-title" className={styles.card}>
              <h2 id="waiting-title">Sent requests <span className={styles.count}>{pending.length}</span></h2>
              <ul className={styles.list}>
                {[...pending, ...declined].map(c => (
                  <li key={c.id} className={styles.row} data-testid="my-request" data-state={c.status}>
                    <Avatar id={c.mentor.id} name={c.mentor.name} url={c.mentor.avatar_url} size={40} />
                    <div className={styles.who}>
                      <h3><Link href={`/mentors/${encodeURIComponent(c.mentor.id)}`}>{c.mentor.name}</Link></h3>
                      <p className={`${styles.status} ${styles[c.status]}`}>{STATUS_TEXT[c.status]}{c.responded_at ? `, ${timeAgo(c.responded_at)}` : `, asked ${timeAgo(c.created_at)}`}</p>
                    </div>
                    <div className={styles.actions}>
                      {c.status === "pending" && <button className={styles.textButton} disabled={busy === c.id}
                        onClick={() => void act(c, async () => { await removeConnection(c); return null; }, `Request to ${c.mentor.name} withdrawn.`)}>Withdraw</button>}
                      {c.status === "declined" && <Link className={styles.link} href="/discover">Find another mentor</Link>}
                    </div>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {!isMentor && others.length > 0 && (
            <section id="suggested" aria-labelledby="suggested-title" className={styles.card}>
              <h2 id="suggested-title">Mentors you could ask</h2>
              <p className={styles.muted}>Mentors on Mentora, those with open times first. <Link className={styles.link} href="/discover">Describe what you need</Link> to see the best fits first.</p>
              <ul className={styles.people}>
                {others.map(m => (
                  <li key={m.user_id} className={styles.person} data-testid="suggested-mentor">
                    <div className={styles.personCover} aria-hidden="true" />
                    <Avatar id={m.user_id} name={m.name} url={m.avatar_url} size={72} />
                    <h3><Link href={`/mentors/${encodeURIComponent(m.user_id)}`}>{m.name}</Link></h3>
                    <p className={styles.personNeed}>{m.headline || [...m.courses.map(c => c.toUpperCase()), ...m.subjects].slice(0, 3).join(", ")}</p>
                    <p className={styles.since}>{m.available_slots ? `${m.available_slots} open times` : "No open times now"}</p>
                    <div className={styles.personActions}>
                      <ConnectAction me={me} mentor={{ id: m.user_id, name: m.name, avatar_url: m.avatar_url ?? null }}
                        connection={connectionWith(items, m.user_id)} sample={sample} message="" course={m.courses[0] ?? ""}
                        onChange={next => { upsert(next); setNotice(`Request sent to ${m.name}. You can book once they accept.`); }}
                        className={styles.secondary} />
                    </div>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}

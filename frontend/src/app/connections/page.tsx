"use client";

/**
 * Connections (specs/008-mentor-connections). A learner asks a mentor to connect from
 * discovery; the mentor accepts or declines here. Only accepted learners see the
 * mentor's open times and can book. UI only: until the server has /api/connections the
 * requests are sample data kept in this browser (labelled on screen).
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import { timeAgo } from "@/components/feed/PostCard";
import { STATUS_TEXT, bookingHrefFor, removeConnection, respondToConnection, type Connection } from "@/lib/connection-api";
import { grotesk } from "@/lib/fonts";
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
  const { items, setItems, sample, loaded, error: loadError, reload } = useConnections(user?.id);

  useEffect(() => {
    let alive = true;
    loadSession().then(session => {
      if (!alive) return;
      if (!session.user) { router.replace(loginHref("/connections", session.expired ? "expired" : "signin")); return; }
      if (needsOnboarding(session.user)) { router.replace("/onboarding?next=%2Fconnections"); return; }
      setUser(session.user);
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

  if (!user || !loaded) return <div className={`${styles.page} ${grotesk.className}`}><p className={styles.muted} aria-busy="true">{error || "Loading requests…"}</p></div>;

  const isMentor = user.role === "mentor";
  const pending = items.filter(c => c.status === "pending");
  const accepted = items.filter(c => c.status === "accepted");
  const declined = items.filter(c => c.status === "declined");

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <header className={styles.heading}>
        <h1>{isMentor ? "Learners who want to work with you" : "Your mentor requests"}</h1>
        <p>{isMentor
          ? "Accept a learner and they can see your open times and book a session. Decline and they are told you can't take them right now."
          : "Mentors share their open times with learners they have accepted. Once a mentor says yes, you can book."}</p>
        {sample && <p className={styles.sampleNote}><span className={styles.sample} title="The connections service is not on the server yet">Sample</span> Requests are saved on this device only until the connections service is ready. Switch demo accounts in this browser to try both sides.</p>}
      </header>

      <div aria-live="polite">
        {(error || loadError) && <div role="alert" className={styles.error}><span>{error || loadError}</span><button onClick={() => void reload()}>Try again</button></div>}
        {notice && <div role="status" className={styles.success}>{notice}</div>}
      </div>

      {isMentor ? (
        <>
          <section aria-labelledby="incoming" className={styles.section}>
            <h2 id="incoming">New requests <span className={styles.count}>{pending.length}</span></h2>
            {pending.length === 0 ? <p className={styles.empty}>No new requests. Learners who swipe right on your profile appear here.</p> : (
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
                      <button className={styles.primary} disabled={busy === c.id}
                        onClick={() => void act(c, () => respondToConnection(c, true, sample), `${c.learner.name} can now see your open times and book.`)}>Accept</button>
                      <button className={styles.secondary} disabled={busy === c.id}
                        onClick={() => void act(c, () => respondToConnection(c, false, sample), `Declined ${c.learner.name}.`)}>Decline</button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </section>
          <section aria-labelledby="learners" className={styles.section}>
            <h2 id="learners">Your learners <span className={styles.count}>{accepted.length}</span></h2>
            {accepted.length === 0 ? <p className={styles.empty}>Learners you accept appear here.</p> : (
              <ul className={styles.list}>
                {accepted.map(c => (
                  <li key={c.id} className={styles.row} data-testid="connected-learner">
                    <Avatar id={c.learner.id} name={c.learner.name} url={c.learner.avatar_url} size={40} />
                    <div className={styles.who}><h3>{c.learner.name}</h3>{c.message && <p className={styles.muted}>{c.message}</p>}</div>
                    <div className={styles.actions}>
                      <Link className={styles.link} href="/booking">Your open times</Link>
                      <button className={styles.textButton} disabled={busy === c.id}
                        onClick={() => void act(c, async () => { await removeConnection(c, sample); return null; }, `${first(c.learner.name)} can no longer book new sessions with you. Booked sessions stay.`)}>Remove</button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      ) : (
        <section aria-labelledby="mine" className={styles.section}>
          <h2 id="mine" className={styles.srOnly}>Requests</h2>
          {items.length === 0 ? (
            <div className={styles.empty}>
              <p>You have not asked a mentor yet.</p>
              <Link className={styles.primaryLink} href="/discover">Find a mentor</Link>
            </div>
          ) : (
            <ul className={styles.list}>
              {[...accepted, ...pending, ...declined].map(c => (
                <li key={c.id} className={styles.row} data-testid="my-request" data-state={c.status}>
                  <Avatar id={c.mentor.id} name={c.mentor.name} url={c.mentor.avatar_url} size={40} />
                  <div className={styles.who}>
                    <h3><Link href={`/mentors/${encodeURIComponent(c.mentor.id)}`}>{c.mentor.name}</Link></h3>
                    <p className={`${styles.status} ${styles[c.status]}`}>{STATUS_TEXT[c.status]}{c.responded_at ? `, ${timeAgo(c.responded_at)}` : `, asked ${timeAgo(c.created_at)}`}</p>
                  </div>
                  <div className={styles.actions}>
                    {c.status === "accepted" && <Link className={styles.primaryLink} href={bookingHrefFor(c)}>Book a time</Link>}
                    {c.status === "pending" && <button className={styles.textButton} disabled={busy === c.id}
                      onClick={() => void act(c, async () => { await removeConnection(c, sample); return null; }, `Request to ${c.mentor.name} withdrawn.`)}>Withdraw</button>}
                    {c.status === "declined" && <Link className={styles.link} href="/discover">Find another mentor</Link>}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
    </div>
  );
}

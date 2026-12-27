"use client";

/**
 * Your sessions (UC-04 entry): every confirmed session, each opening its own study room
 * (/study-room). Old links /learn?workspace=<id> forward to that room.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Avatar from "@/components/discovery/Avatar";
import StudySkeleton from "@/components/StudySkeleton";
import styles from "@/components/study/study.module.css";
import { listBookings, sessionPhase, type Booking, type SessionPhase } from "@/lib/booking-api";
import { grotesk } from "@/lib/fonts";
import { isUnauthenticated, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";
import { sessionWhen } from "@/lib/use-study-session";
import { roomHref } from "@/lib/workspace-api";

const REFRESH_MS = 30_000;

function startsIn(b: Booking, now: number): string {
  const minutes = Math.round((new Date(b.starts_at).getTime() - now) / 60_000);
  if (minutes <= 0) return "Happening now";
  if (minutes < 60) return `Starts in ${minutes} min`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `Starts in ${hours} h`;
  const days = Math.round(hours / 24);
  return `In ${days} day${days === 1 ? "" : "s"}`;
}

export default function SessionsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [now, setNow] = useState(0);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");

  useEffect(() => {
    const workspace = new URLSearchParams(location.search).get("workspace");
    if (workspace) { router.replace(roomHref(workspace)); return; }
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) { router.replace(loginHref("/learn", session.expired ? "expired" : "signin")); return; }
        if (needsOnboarding(session.user)) { router.replace("/onboarding?next=%2Flearn"); return; }
        const items = await listBookings();
        if (!alive) return;
        setUser(session.user); setBookings(items.filter(b => b.status === "confirmed")); setNow(Date.now()); setStatus("ready");
      } catch (e) {
        if (!alive) return;
        if (isUnauthenticated(e)) { router.replace(loginHref("/learn", "expired")); return; }
        setError((e as Error).message); setStatus("error");
      }
    })();
    return () => { alive = false; };
  }, [router]);

  // Keep the groups and "Starts in …" true while the page stays open, and pick up new bookings.
  useEffect(() => {
    if (status !== "ready") return;
    let alive = true;
    const timer = setInterval(() => {
      setNow(Date.now());
      listBookings().then(items => { if (alive) setBookings(items.filter(b => b.status === "confirmed")); }).catch(() => undefined);
    }, REFRESH_MS);
    return () => { alive = false; clearInterval(timer); };
  }, [status]);

  if (status !== "ready" || !user) {
    return (
      <div className={`${styles.list} ${grotesk.className}`}>
        <div className={styles.listInner}>
          {status === "error"
            ? <div role="alert" className={styles.error}><span>{error}</span><button onClick={() => location.reload()}>Try again</button></div>
            : <StudySkeleton rows={3} label="Loading your sessions…" />}
        </div>
      </div>
    );
  }

  const isMentor = user.role === "mentor";
  const groups: { phase: SessionPhase; title: string; items: Booking[] }[] = [
    { phase: "now", title: "Happening now", items: bookings.filter(b => sessionPhase(b, now) === "now") },
    { phase: "upcoming", title: "Coming up", items: bookings.filter(b => sessionPhase(b, now) === "upcoming") },
    { phase: "past", title: "Earlier sessions", items: bookings.filter(b => sessionPhase(b, now) === "past").reverse() },
  ];

  return (
    <div className={`${styles.list} ${grotesk.className}`}>
      <div className={styles.listInner}>
        <header className={styles.listHead}>
          <h1>Your study sessions</h1>
          <p>Each booked session has its own private study room with shared notes and a whiteboard. After the session, the wrap-up turns your saved notes into revision.</p>
        </header>

        {bookings.length === 0 ? (
          <div className={styles.listEmpty} data-testid="no-sessions">
            <h2>No booked sessions yet</h2>
            <p>{isMentor ? "When a learner you accepted books one of your open times, the session appears here." : "Connect with a mentor and book one of their open times. The session and its study room appear here."}</p>
            <Link className={styles.primary} href={isMentor ? "/booking" : "/discover"}>{isMentor ? "Publish open times" : "Find a mentor"}</Link>
          </div>
        ) : groups.filter(g => g.items.length).map(group => (
          <section key={group.phase} className={styles.group} aria-labelledby={`g-${group.phase}`}>
            <h2 id={`g-${group.phase}`}>{group.title} <span>{group.items.length}</span></h2>
            <ul>
              {group.items.map(b => {
                const partner = isMentor ? b.learner_name : b.mentor_name;
                return (
                  <li key={b.id} className={`${styles.session} ${group.phase === "now" ? styles.sessionNow : ""}`} data-testid="session">
                    <Avatar id={isMentor ? `learner-${b.learner_name}` : b.mentor_id} name={partner} url={null} size={48} />
                    <div className={styles.sessionInfo}>
                      <h3>{b.topic}</h3>
                      <p>with {partner} · {sessionWhen(b)}</p>
                      {group.phase !== "past" && <p className={styles.when}>{startsIn(b, now)}</p>}
                    </div>
                    <Link className={group.phase === "past" ? styles.secondary : styles.primary} href={`/study-room?booking=${encodeURIComponent(b.id)}`}>
                      {group.phase === "past" ? "Open notes" : "Enter study room"}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </section>
        ))}
        <p className={styles.muted}>Need another time? <Link href="/booking">Manage bookings</Link></p>
      </div>
    </div>
  );
}

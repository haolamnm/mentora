"use client";

/**
 * Booking (UC-03) reached from discovery (S4-13) with server-backed hold, conflict,
 * confirmation and cancellation states (S4-14). Uses only the PA3 booking API; the
 * mentor header uses the published profile from discovery (labelled Sample where the
 * profile service does not return a field yet).
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import ConnectAction from "@/components/connections/ConnectAction";
import Avatar from "@/components/discovery/Avatar";
import WeekGrid from "@/components/booking/WeekGrid";
import {
  DURATIONS, HOLD_MINUTES, calendarHref, cancelBooking, confirmBooking, holdSlot, listBookings, listSlots,
  offsetFromHold, publishSlot, serverClockOffset, type Booking, type Slot,
} from "@/lib/booking-api";
import { acceptedMentorIds, connectionWith } from "@/lib/connection-api";
import { EMPTY_QUERY, credentialText, queryToParams } from "@/lib/discovery-api";
import { grotesk } from "@/lib/fonts";
import { findMentor } from "@/lib/mentor-lookup";
import { toMentorView, type MentorView } from "@/lib/mentor-preview";
import { isUnauthenticated, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";
import { useConnections } from "@/lib/use-connections";
import styles from "./booking.module.css";

const VN = { timeZone: "Asia/Ho_Chi_Minh" } as const;
const day = (iso: string) => new Intl.DateTimeFormat("en-GB", { weekday: "long", day: "numeric", month: "short", ...VN }).format(new Date(iso));
const shortDay = (iso: string) => new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric", month: "short", ...VN }).format(new Date(iso));
const time = (iso: string) => new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", ...VN }).format(new Date(iso));
const clock = (seconds: number) => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;

type Context = { mentorId: string; topic: string; course: string };
type MentorStatus = "none" | "loading" | "found" | "missing";
type Done = { id: string; workspace_id: string; when: string; mentor: string };

export default function BookingPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [context, setContext] = useState<Context>({ mentorId: "", topic: "", course: "" });
  const [mentor, setMentor] = useState<MentorView | null>(null);
  const [mentorStatus, setMentorStatus] = useState<MentorStatus>("none");
  const [showAll, setShowAll] = useState(false);
  const [slots, setSlots] = useState<Slot[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [selected, setSelected] = useState("");
  const [topic, setTopic] = useState("");
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(true);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [done, setDone] = useState<Done | null>(null);
  const [offset, setOffset] = useState(0);
  const [tick, setTick] = useState(0);
  const [startsAt, setStartsAt] = useState("");
  const [duration, setDuration] = useState<number>(60);
  const [cancelId, setCancelId] = useState("");
  const [focusAt, setFocusAt] = useState("");
  const connections = useConnections(user?.id);

  const signIn = useCallback((expired: boolean) => {
    router.replace(loginHref(`${location.pathname}${location.search}`, expired ? "expired" : "signin"));
  }, [router]);

  const refresh = useCallback(async () => {
    const [nextSlots, nextBookings] = await Promise.all([listSlots(), listBookings()]);
    setSlots(nextSlots); setBookings(nextBookings);
    // A hold survives a page refresh: reselect the slot the server says is yours.
    const mine = nextSlots.find(s => s.state === "held_by_you");
    setSelected(current => current || mine?.id || "");
  }, []);

  useEffect(() => {
    let alive = true;
    async function load() {
      const params = new URLSearchParams(location.search);
      const next: Context = { mentorId: params.get("mentor") || "", topic: params.get("topic") || "", course: params.get("course") || "" };
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) { signIn(session.expired); return; }
        if (needsOnboarding(session.user)) { router.replace(`/onboarding?next=${encodeURIComponent(location.pathname + location.search)}`); return; }
        setUser(session.user); setContext(next); setTopic(next.topic);
        if (next.mentorId) setMentorStatus("loading");
        const [, skew, found] = await Promise.all([
          refresh(), serverClockOffset(), next.mentorId ? findMentor(next.mentorId).catch(() => null) : Promise.resolve(null),
        ]);
        if (!alive) return;
        setOffset(skew); setTick(Date.now() + skew);
        if (next.mentorId) { setMentor(found ? toMentorView(found) : null); setMentorStatus(found ? "found" : "missing"); }
      } catch (e) {
        if (!alive) return;
        if (isUnauthenticated(e)) { signIn(true); return; }
        setError((e as Error).message);
      } finally { if (alive) setLoading(false); }
    }
    void load();
    return () => { alive = false; };
  }, [refresh, router, signIn]);

  useEffect(() => {
    if (!user) return;
    const timer = setInterval(() => setTick(Date.now() + offset), 1000);
    // Polling, not live push: another learner's hold or booking shows up within 10 s.
    const poll = setInterval(() => { void refresh().catch(() => undefined); }, 10_000);
    return () => { clearInterval(timer); clearInterval(poll); };
  }, [user, offset, refresh]);

  async function run(work: () => Promise<void>) {
    setPending(true); setError(""); setNotice("");
    try { await work(); }
    catch (e) {
      if (isUnauthenticated(e)) { signIn(true); return; }
      setError((e as Error).message);
      await Promise.all([
        refresh().catch(() => undefined),
        connections.reload().catch(() => undefined),
      ]);
    } finally { setPending(false); }
  }

  function choose(slot: Slot) {
    return run(async () => {
      const result = await holdSlot(slot.id);
      const skew = offsetFromHold(result.held_until, Date.now());
      setOffset(skew); setTick(Date.now() + skew);
      setSelected(slot.id); setDone(null);
      await refresh();
      setNotice(`This time is held for you for ${HOLD_MINUTES} minutes. Add your topic to confirm.`);
    });
  }

  function confirm(event: FormEvent) {
    event.preventDefault();
    const chosen = slots.find(s => s.id === selected);
    return run(async () => {
      const result = await confirmBooking(selected, topic.trim(), notes.trim());
      setDone({ id: result.id, workspace_id: result.workspace_id, when: chosen ? `${day(chosen.starts_at)}, ${time(chosen.starts_at)}–${time(chosen.ends_at)}` : "", mentor: chosen?.mentor_name || "" });
      setSelected(""); setTopic(""); setNotes("");
      await refresh();
      setNotice("Booking confirmed. It is saved for you and your mentor.");
    });
  }

  function cancel(booking: Booking) {
    return run(async () => {
      await cancelBooking(booking.id);
      setCancelId(""); await refresh();
      setNotice("Booking cancelled. The time is open for other learners again, and the booking stays in your history.");
    });
  }

  function publish(event: FormEvent) {
    event.preventDefault();
    const iso = new Date(`${startsAt}+07:00`).toISOString();
    return run(async () => {
      await publishSlot(iso, duration);
      setStartsAt(""); setFocusAt(iso); await refresh();
      setNotice(`Published a ${duration}-minute session. Learners can book it now.`);
    });
  }

  /** Painted on the week grid: one POST /slots per session, stopping at the first refusal. */
  function publishPainted(starts: string[], minutes: number, label: string) {
    return run(async () => {
      let made = 0;
      try {
        for (const iso of starts) { await publishSlot(iso, minutes); made += 1; }
      } finally {
        setFocusAt(starts[0]);
        if (made < starts.length) await refresh().catch(() => undefined);
      }
      await refresh();
      setNotice(made === 1 ? `Published a ${minutes}-minute session (${label}). Learners you accepted can book it now.`
        : `Published ${made} sessions of ${minutes} minutes (${label}). Learners you accepted can book them now.`);
    });
  }

  // Learners only see open times of mentors who accepted them (spec 008). A time they
  // already hold stays visible. Mentors see their own times as before.
  const allowed = useMemo(() => acceptedMentorIds(connections.items), [connections.items]);
  const gated = user?.role === "learner";
  const connection = context.mentorId ? connectionWith(connections.items, context.mentorId) : undefined;
  const connected = !gated || connection?.status === "accepted";
  const focused = !!context.mentorId && mentorStatus !== "missing" && !showAll;
  const visible = useMemo(() => slots.filter(s =>
    (!gated || allowed.has(s.mentor_id) || s.state === "held_by_you") && (!focused || s.mentor_id === context.mentorId),
  ), [slots, focused, context.mentorId, gated, allowed]);
  const openCount = visible.filter(s => s.state === "available" || s.state === "held_by_you").length;

  if (loading || (user?.role === "learner" && !connections.loaded)) return <div className={`${styles.page} ${grotesk.className}`}><div className={styles.empty} aria-busy="true">Loading open times…</div></div>;
  if (!user) return <div className={`${styles.page} ${grotesk.className}`}>{error && <div role="alert" className={styles.error}>{error} <button onClick={() => location.reload()}>Try again</button></div>}</div>;

  const isLearner = user.role === "learner";
  const slot = slots.find(s => s.id === selected);
  const remaining = slot?.state === "held_by_you" && slot.held_until ? Math.max(0, Math.ceil((new Date(slot.held_until).getTime() - tick) / 1000)) : 0;
  const holding = !!slot && slot.state === "held_by_you" && remaining > 0;
  const now = tick;
  const upcoming = bookings.filter(b => b.status === "confirmed" && new Date(b.ends_at).getTime() > now);
  const history = bookings.filter(b => !upcoming.includes(b));
  const firstName = mentor?.name.replace(/\s*\(.*\)$/, "") || "This mentor";
  const backToDiscover = `/discover${(() => { const p = queryToParams({ ...EMPTY_QUERY, course: context.course, goal: context.topic }); return p ? `?${p}` : ""; })()}`;

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <header className={styles.heading}>
        <div>
          <h1>{user.role === "mentor" ? "Your open times" : mentor && !connected ? `Connect with ${firstName}` : mentor ? `Book a session with ${firstName}` : "Book a session with a mentor"}</h1>
          <p className={styles.subtitle}>{user.role === "mentor"
            ? "Paint when you are free on the week grid. Learners you accepted can hold and book those times. All times are Vietnam time (UTC+7)."
            : "Once a mentor accepts you, pick one of their open times, say what you are stuck on, and the session is saved for both of you. All times are Vietnam time (UTC+7)."}</p>
        </div>
      </header>

      <div aria-live="polite" className={styles.feedback}>
        {error && <div role="alert" className={styles.error}><span>{error}</span><button onClick={() => void run(refresh)}>Refresh times</button></div>}
        {notice && <div role="status" className={styles.success}>{notice}</div>}
      </div>

      {mentorStatus === "found" && mentor && (
        <section className={styles.mentorContext} aria-label="Mentor you chose" data-testid="mentor-context">
          <Avatar id={mentor.user_id} name={mentor.name} url={mentor.avatar_url} size={64} />
          <div>
            <h2>{mentor.name}</h2>
            {mentor.headline && <p>{mentor.headline} {mentor.sample.profile && <span className={styles.sample} title="Sample data: the profile service does not return this yet">Sample</span>}</p>}
            <p className={styles.contextMeta}><span>{credentialText(mentor.match.credential_status)}</span>{context.course && <span>For {context.course.toUpperCase()}</span>}</p>
          </div>
          <nav className={styles.contextLinks} aria-label="Mentor links">
            <Link href={`/mentors/${encodeURIComponent(mentor.user_id)}`}>View profile</Link>
            <Link href={backToDiscover}>Back to suggestions</Link>
          </nav>
        </section>
      )}
      {mentorStatus === "found" && mentor && !connected && (
        <section className={styles.gate} data-testid="connect-gate" data-state={connection?.status ?? "none"} aria-labelledby="gate-title">
          <div>
            <h2 id="gate-title">{connection?.status === "pending" ? `Waiting for ${firstName} to accept` : connection?.status === "declined" ? `${firstName} can't take new learners right now` : `Connect with ${firstName} first`}</h2>
            <p>{connection?.status === "pending"
              ? `${firstName} has your request and what you need. Their open times appear here as soon as they accept.`
              : connection?.status === "declined"
                ? "You can ask again later, or find another mentor who fits."
                : `Mentors share their open times only with learners they have accepted. Send ${firstName} what you need, and you can book once they say yes.`}</p>
            {connections.sample && <p className={styles.gateNote}><span className={styles.sample} title="The connections service is not on the server yet">Sample</span> Requests are saved on this device until the connections service is ready.</p>}
          </div>
          <div className={styles.gateActions}>
            <ConnectAction me={{ id: user.id, name: user.name, avatar_url: null }} mentor={{ id: mentor.user_id, name: mentor.name, avatar_url: mentor.avatar_url ?? null }}
              connection={connection} sample={connections.sample} message={topic || context.topic} course={context.course}
              onChange={next => connections.setItems(list => [next, ...list.filter(c => c.mentor.id !== next.mentor.id)])}
              className={styles.primary} />
            <Link className={styles.secondary} href={backToDiscover}>Find another mentor</Link>
          </div>
        </section>
      )}
      {mentorStatus === "missing" && (
        <div className={styles.recover} role="alert" data-testid="mentor-missing">
          <div><strong>This mentor&rsquo;s profile is no longer available.</strong><span>They may have hidden it, or the link is wrong. Open times from other mentors are shown below.</span></div>
          <Link href={backToDiscover}>Find another mentor</Link>
        </div>
      )}

      {done && (
        <section className={styles.done} data-testid="booking-done" aria-labelledby="done-title">
          <h2 id="done-title">You&rsquo;re booked{done.mentor ? ` with ${done.mentor}` : ""}</h2>
          {done.when && <p>{done.when}</p>}
          <div className={styles.doneActions}>
            <Link className={styles.primaryLink} href={`/study-room?workspace=${encodeURIComponent(done.workspace_id)}`}>Open the study room</Link>
            <a href={calendarHref(done.id)}>Add to calendar (.ics)</a>
          </div>
        </section>
      )}

      {!(focused && !connected) && <div className={`${styles.columns} ${isLearner ? "" : styles.single}`}>
        <section className={styles.availability} aria-labelledby="availability-title">
          <div className={styles.sectionhead}>
            <h2 id="availability-title">Mentor availability</h2>
            <button className={styles.textButton} disabled={pending} onClick={() => void run(async () => { await refresh(); setNotice("Open times refreshed."); })}>Refresh</button>
          </div>
          <p className={styles.description}>
            {focused && mentor ? `${firstName}'s open times` : gated ? "Open times from mentors you are connected with" : "Your open times"}
            {context.mentorId && mentorStatus === "found" && (
              <button className={styles.textButton} onClick={() => setShowAll(v => !v)}>{showAll ? `Only ${firstName}` : "Show all my mentors"}</button>
            )}
          </p>

          {gated && allowed.size === 0 && visible.length === 0 ? (
            <div className={styles.empty} data-testid="no-connections">
              <strong>You are not connected with a mentor yet.</strong>
              <p>Find a mentor who fits what you need and ask to connect. Their open times appear here once they accept.</p>
              <div className={styles.emptyActions}><Link className={styles.secondary} href={backToDiscover}>Find a mentor</Link></div>
            </div>
          ) : isLearner && (visible.length === 0 || (focused && openCount === 0)) ? (
            <div className={styles.empty} data-testid="no-open-times">
              <strong>{focused ? `${firstName} has no open times right now.` : "No open times right now."}</strong>
              <p>{focused ? "Mentors publish new hours often. You can check back later or see who else can help." : "Mentors have not published new hours yet."}</p>
              <div className={styles.emptyActions}>
                {focused && <button className={styles.secondary} onClick={() => setShowAll(true)}>Show all my mentors&rsquo; times</button>}
                <Link className={styles.secondary} href={backToDiscover}>Find another mentor</Link>
              </div>
            </div>
          ) : (
            <WeekGrid slots={visible} bookings={upcoming} selectedId={selected} mode={isLearner ? "learner" : "mentor"} disabled={pending}
              showMentor={!focused} now={tick} focus={focusAt} onPick={slot => void choose(slot)} onPublish={(a, m, l) => void publishPainted(a, m, l)} />
          )}
          <p className={styles.footnote}>A hold keeps a time for you for {HOLD_MINUTES} minutes, timed by the server. Times refresh every 10 seconds, and the server checks again when you confirm, so two learners can never book the same time.</p>

          {user.role === "mentor" && (
            <form onSubmit={e => void publish(e)} className={styles.mentorform}>
              <h3>Publish availability</h3>
              <p className={styles.description}>Or type a start time instead of painting.</p>
              <div className={styles.publishRow}>
                <div><label htmlFor="starts-at">Start (Vietnam time)</label><input id="starts-at" type="datetime-local" required value={startsAt} onChange={e => setStartsAt(e.target.value)} /></div>
                <div><label htmlFor="duration">Length</label><select id="duration" value={duration} onChange={e => setDuration(Number(e.target.value))}>{DURATIONS.map(m => <option key={m} value={m}>{m} minutes</option>)}</select></div>
              </div>
              <button className={styles.primary} disabled={pending || !startsAt}>Publish {duration}-minute slot</button>
              <small>Future times only. A time that overlaps one of your open times is rejected. Only learners you accepted can see and book your times. <Link href="/connections">Review requests</Link></small>
            </form>
          )}
        </section>

        {isLearner && <section className={styles.brief} aria-labelledby="brief-title">
          <h2 id="brief-title">What do you want to work on?</h2>
          {isLearner ? (
            <form onSubmit={e => void confirm(e)}>
              <div className={styles.summary} data-testid="hold-panel">
                {!slot ? <><strong>No time chosen yet</strong><span>Choose an open time to hold it for {HOLD_MINUTES} minutes.</span></>
                  : holding ? <><strong>{shortDay(slot.starts_at)} · {time(slot.starts_at)} – {time(slot.ends_at)}</strong><span className={remaining <= 60 ? styles.urgent : undefined}>Held for you: <b data-testid="hold-timer">{clock(remaining)}</b> left</span></>
                  : slot.state === "available" ? (
                    <div data-testid="hold-expired"><strong>Your hold ended</strong><span>The time is still open. Hold it again to keep your topic and questions.</span>
                      <button type="button" className={styles.secondary} disabled={pending} onClick={() => void choose(slot)}>Hold this time again</button></div>
                  ) : (
                    <div data-testid="hold-lost"><strong>Someone else took this time</strong><span>Your topic and questions are kept. Choose another open time.</span></div>
                  )}
              </div>
              <label htmlFor="topic">Session topic</label>
              <input id="topic" placeholder="e.g. Understanding AVL tree rotations" required minLength={3} maxLength={160} value={topic} onChange={e => setTopic(e.target.value)} />
              {context.topic && topic === context.topic && <small>From what you told discovery. Edit it if you like.</small>}
              <label htmlFor="notes">Questions for your mentor <span>(optional)</span></label>
              <textarea id="notes" rows={3} maxLength={2000} placeholder="What have you tried? Where are you getting stuck?" value={notes} onChange={e => setNotes(e.target.value)} />
              <button className={styles.primary} disabled={pending || !holding || topic.trim().length < 3}>{pending ? "Saving…" : "Confirm booking"}</button>
              <p className={styles.footnote}>Free peer session, no payment. After you confirm you get a private study workspace and a calendar file. No meeting link or email is sent.</p>
            </form>
          ) : (
            <div className={styles.summary}><strong>Only learner accounts can book</strong><span>Sign in with a learner account to book.</span></div>
          )}
        </section>}
      </div>}

      <section className={styles.bookings} aria-labelledby="bookings-title">
        <div className={styles.sectionhead}>
          <h2 id="bookings-title">{isLearner ? "Your bookings" : "Your learner sessions"}</h2>
          <span className={styles.badge}>{upcoming.length} upcoming</span>
        </div>
        {upcoming.length === 0 && <p className={styles.empty}>No upcoming sessions. Confirmed sessions appear here and stay after refresh.</p>}
        <div className={styles.bookinglist}>{upcoming.map(b => (
          <BookingRow key={b.id} booking={b} isLearner={isLearner} pending={pending}
            confirming={cancelId === b.id} onAsk={() => setCancelId(b.id)} onKeep={() => setCancelId("")} onCancel={() => void cancel(b)} />
        ))}</div>
        {history.length > 0 && (
          <details className={styles.history} data-testid="booking-history">
            <summary>History ({history.length})</summary>
            <div className={styles.bookinglist}>{history.map(b => <BookingRow key={b.id} booking={b} isLearner={isLearner} pending={pending} past />)}</div>
          </details>
        )}
      </section>
    </div>
  );
}

type RowProps = { booking: Booking; isLearner: boolean; pending: boolean; past?: boolean; confirming?: boolean; onAsk?: () => void; onKeep?: () => void; onCancel?: () => void };

function BookingRow({ booking: b, isLearner, pending, past, confirming, onAsk, onKeep, onCancel }: RowProps) {
  const status = b.status === "cancelled" ? "cancelled" : past ? "past" : "confirmed";
  return (
    <article data-testid="booking" className={styles.booking}>
      <div className={styles.bookingdate}><strong>{shortDay(b.starts_at)}</strong><span>{time(b.starts_at)} – {time(b.ends_at)}</span></div>
      <div className={styles.bookinginfo}>
        <h3>{b.topic}</h3>
        <p>{isLearner ? `with ${b.mentor_name}` : `with ${b.learner_name}`}</p>
        {b.notes && <p>{b.notes}</p>}
      </div>
      <div className={styles.bookingactions}>
        <span className={status === "confirmed" ? styles.confirmed : styles.cancelled}>{status}</span>
        {status === "confirmed" && <>
          <a href={calendarHref(b.id)}>Download calendar</a>
          <Link href={`/study-room?booking=${encodeURIComponent(b.id)}`}>Open study room</Link>
          {isLearner && (confirming ? (
            <div className={styles.cancelprompt}><span>Cancel this session?</span>
              <button disabled={pending} onClick={onCancel}>Yes, cancel</button>
              <button onClick={onKeep}>Keep session</button></div>
          ) : <button disabled={pending} onClick={onAsk}>Cancel booking</button>)}
        </>}
      </div>
    </article>
  );
}


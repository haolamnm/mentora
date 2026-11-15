"use client";

import Link from "next/link";
import { FormEvent, useCallback, useEffect, useState } from "react";
import styles from "./booking.module.css";

type User = { id: string; name: string; role: "learner" | "mentor" };
type Slot = { id: string; mentor_id: string; mentor_name: string; starts_at: string; ends_at: string; state: "available" | "held" | "held_by_you" | "booked"; held_until: string | null };
type Booking = { id: string; mentor_name: string; learner_name: string; starts_at: string; ends_at: string; topic: string; notes: string; status: "confirmed" | "cancelled" };

async function api<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, { cache: "no-store", credentials: "same-origin", ...(body !== undefined ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {}) });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = data?.detail;
    throw new Error(typeof detail === "string" ? detail : Array.isArray(detail) ? detail.map((d: { msg: string }) => d.msg).join(" ") : "The API is unavailable. Check the Python server and try again.");
  }
  return data;
}
const date = (value: string) => new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric", month: "short", timeZone: "Asia/Ho_Chi_Minh" }).format(new Date(value));
const time = (value: string) => new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: "Asia/Ho_Chi_Minh" }).format(new Date(value));

export default function BookingPage() {
  const [mentorFilter, setMentorFilter] = useState("");
  const [accounts, setAccounts] = useState<User[]>([]);
  const [user, setUser] = useState<User | null>(null);
  const [slots, setSlots] = useState<Slot[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [selected, setSelected] = useState("");
  const [topic, setTopic] = useState("");
  const [notes, setNotes] = useState("");
  const [pending, setPending] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [now, setNow] = useState(0);
  const [startsAt, setStartsAt] = useState("");
  const [cancelId, setCancelId] = useState("");

  const refresh = useCallback(async () => {
    const [nextSlots, nextBookings] = await Promise.all([api<Slot[]>("/slots"), api<Booking[]>("/bookings")]);
    setSlots(nextSlots); setBookings(nextBookings);
  }, []);

  useEffect(() => {
    let alive = true;
    async function load() {
      setMentorFilter(new URLSearchParams(location.search).get("mentor") || "");
      try {
        const choices = await api<User[]>("/demo/accounts");
        if (!alive) return;
        setAccounts(choices);
        const me = await api<User>("/me").catch(() => null);
        if (alive && me) { setUser(me); await refresh(); }
      } catch (e) { if (alive) setError((e as Error).message); }
      finally { if (alive) setLoading(false); }
    }
    void load();
    return () => { alive = false; };
  }, [refresh]);

  useEffect(() => {
    if (!user) return;
    const clock = setInterval(() => setNow(Date.now()), 1000);
    const poll = setInterval(() => { void refresh().catch((e: Error) => setError(e.message)); }, 10000);
    return () => { clearInterval(clock); clearInterval(poll); };
  }, [user, refresh]);

  const slot = slots.find((s) => s.id === selected);
  const remaining = slot?.held_until ? Math.max(0, Math.ceil((new Date(slot.held_until).getTime() - now) / 1000)) : 0;
  const canConfirm = !!slot && slot.state === "held_by_you" && remaining > 0;

  async function action(work: () => Promise<void>) {
    setPending(true); setError(""); setNotice("");
    try { await work(); }
    catch (e) { setError((e as Error).message); await refresh().catch(() => undefined); }
    finally { setPending(false); }
  }
  async function login(id: string) {
    if (!id) return;
    await action(async () => {
      await api("/demo/login", { user_id: id });
      setUser(await api<User>("/me")); setSelected(""); setCancelId("");
      await refresh();
    });
  }
  async function choose(s: Slot) {
    await action(async () => {
      await api(`/slots/${s.id}/hold`, {});
      setSelected(s.id); setNow(Date.now()); await refresh();
      setNotice("This slot is held for you for 10 minutes. Add your study brief to confirm.");
    });
  }
  async function confirm(e: FormEvent) {
    e.preventDefault();
    await action(async () => {
      await api("/bookings", { slot_id: selected, topic: topic.trim(), notes: notes.trim() });
      setSelected(""); setTopic(""); setNotes(""); await refresh();
      setNotice("Booking confirmed. Your session is saved to the database.");
    });
  }
  async function publish(e: FormEvent) {
    e.preventDefault();
    await action(async () => {
      await api("/slots", { starts_at: new Date(`${startsAt}+07:00`).toISOString(), duration_minutes: 60 });
      setStartsAt(""); await refresh(); setNotice("Availability published. Learners can now book this session.");
    });
  }
  const visibleSlots = slots.filter(s => !mentorFilter || s.mentor_id === mentorFilter);
  const active = bookings.filter((b) => b.status === "confirmed");

  return <div className={styles.page}>
    <div className={styles.topline}><span>MENTORA / SESSION BOOKING</span><span>PA3 · Working full-stack demo</span></div>
    <header className={styles.heading}>
      <div><p className={styles.eyebrow}>MAKE TIME FOR PROGRESS</p><h1>Your next breakthrough<br />starts with a session.</h1><p className={styles.subtitle}>Pick a time, share your goal, and learn with a peer mentor.</p></div>
      <div className={styles.account}><label htmlFor="demo-account">Local demo account</label><select id="demo-account" value={user?.id || ""} disabled={pending || loading} onChange={(e) => void login(e.target.value)}><option value="" disabled>Select an account</option>{accounts.map((a) => <option key={a.id} value={a.id}>{a.name} · {a.role}</option>)}</select><small>Synthetic accounts · demo sign-in, not Google OAuth</small></div>
    </header>
    <div aria-live="polite" className={styles.feedback}>
      {error && <div role="alert" className={styles.error}>{error} <button onClick={() => window.location.reload()}>Retry</button></div>}
      {notice && <div role="status" className={styles.success}>{notice}</div>}
    </div>
    {loading ? <div className={styles.empty}>Connecting to the booking service…</div> : !user ? <div className={styles.welcome}><div className={styles.step}>01</div><h2>Start with a demo account</h2><p>Choose Anh Tri or Minh Tran to book a session. Choose Hao Lam to publish mentor availability.</p><p>Bookings, slot holds and cancellations are saved in PostgreSQL.</p></div> : <>
    <div className={styles.statusbar}><span><i /> Python API + PostgreSQL</span><span>Signed in as <strong>{user.name}</strong></span><span>All times: Vietnam (UTC+7)</span><button disabled={pending} onClick={() => void action(async () => { await refresh(); setNotice("Availability and bookings refreshed."); })}>Refresh data ↻</button></div>
    <div className={styles.columns}>
      <section className={styles.availability} aria-labelledby="availability-title">
        <div className={styles.sectionhead}><div><p className={styles.eyebrow}>01 / FIND YOUR TIME</p><h2 id="availability-title">Mentor availability</h2></div><span className={styles.badge}>60-minute sessions</span></div>
        <p className={styles.description}>{mentorFilter ? (visibleSlots[0]?.mentor_name || "Selected mentor") : "Published mentor availability"} · Peer mentoring</p>
        {visibleSlots.length === 0 ? <p className={styles.empty}>No upcoming slots. Ask the mentor to publish availability.</p> : <div className={styles.slots}>{visibleSlots.map((s) => <button key={s.id} data-testid="slot" data-state={s.state} aria-pressed={selected === s.id} aria-label={`${date(s.starts_at)}, ${time(s.starts_at)}, ${s.state.replaceAll("_", " ")}`} disabled={pending || user.role !== "learner" || s.state === "booked" || s.state === "held"} onClick={() => void choose(s)} className={`${styles.slot} ${selected === s.id ? styles.selected : ""}`}><span>{date(s.starts_at)}</span><strong>{time(s.starts_at)} – {time(s.ends_at)}</strong><small>{s.state === "available" ? "Available →" : s.state === "held_by_you" ? "Held for you" : s.state === "held" ? "Held by another learner" : "Booked"}</small></button>)}</div>}
        <p className={styles.footnote}>Slot holds expire after 10 minutes. Availability refreshes every 10 seconds. Final availability is checked again when you confirm.</p>
        {user.role === "mentor" && <form onSubmit={(e) => void publish(e)} className={styles.mentorform}><h3>Publish availability</h3><label htmlFor="starts-at">Session start (Vietnam time)</label><input id="starts-at" type="datetime-local" required value={startsAt} onChange={(e) => setStartsAt(e.target.value)} /><button className={styles.primary} disabled={pending || !startsAt}>Publish 60-minute slot</button><small>Future times only. Overlapping slots are rejected.</small></form>}
      </section>
      <section className={styles.brief} aria-labelledby="brief-title"><p className={styles.eyebrow}>02 / SET YOUR INTENTION</p><h2 id="brief-title">A little prep goes a long way.</h2><p className={styles.description}>Tell your mentor what you want to understand.</p>
      {user.role === "learner" ? <form onSubmit={(e) => void confirm(e)}><div className={styles.summary}>{slot ? <><strong>{date(slot.starts_at)} · {time(slot.starts_at)} – {time(slot.ends_at)}</strong><span>{canConfirm ? `Your hold: ${Math.floor(remaining / 60)}:${String(remaining % 60).padStart(2, "0")} remaining` : "Hold expired. Select an available slot again."}</span></> : <><strong>No time selected yet</strong><span>Select an available slot to place a real hold.</span></>}</div><label htmlFor="topic">Session topic</label><input id="topic" placeholder="e.g. Understanding AVL tree rotations" required minLength={3} maxLength={160} value={topic} onChange={(e) => setTopic(e.target.value)} /><label htmlFor="notes">Questions for your mentor <span>(optional)</span></label><textarea id="notes" rows={3} maxLength={2000} placeholder="What have you tried? Where are you getting stuck?" value={notes} onChange={(e) => setNotes(e.target.value)} /><button className={styles.primary} disabled={pending || !canConfirm || topic.trim().length < 3}>{pending ? "Saving…" : "Confirm booking →"}</button><p className={styles.footnote}>Free peer session. No payment required. A calendar file is available after confirmation; no Meet link or email is generated.</p></form> : <div className={styles.summary}><strong>Mentor workspace</strong><span>Publish your open hours on the left. Confirmed learner sessions appear below.</span></div>}
      </section>
    </div>
    <section className={styles.bookings} aria-labelledby="bookings-title"><div className={styles.sectionhead}><div><p className={styles.eyebrow}>03 / KEEP THE MOMENTUM</p><h2 id="bookings-title">{user.role === "mentor" ? "Your learner sessions" : "Your bookings"}</h2></div><span className={styles.badge}>{active.length} confirmed</span></div>
      {!bookings.length ? <p className={styles.empty}>No bookings yet. Your confirmed sessions will appear here and stay saved after refresh.</p> : <div className={styles.bookinglist}>{bookings.map((b) => <article key={b.id} data-testid="booking" className={styles.booking}><div className={styles.bookingdate}><strong>{date(b.starts_at)}</strong><span>{time(b.starts_at)} – {time(b.ends_at)}</span></div><div className={styles.bookinginfo}><h3>{b.topic}</h3><p>{user.role === "mentor" ? b.learner_name : b.mentor_name}</p>{b.notes && <p>{b.notes}</p>}<small>Booking {b.id.slice(0, 8)}</small></div><div className={styles.bookingactions}><span className={b.status === "confirmed" ? styles.confirmed : styles.cancelled}>{b.status}</span>{b.status === "confirmed" && <><a href={`/api/bookings/${b.id}/calendar`}>Download calendar</a><Link href="/learn">Open learning workspace →</Link>{user.role === "learner" && (cancelId === b.id ? <div className={styles.cancelprompt}><span>Cancel this session?</span><button disabled={pending} onClick={() => void action(async () => { await api(`/bookings/${b.id}/cancel`, {}); setCancelId(""); await refresh(); setNotice("Booking cancelled. The slot is available again."); })}>Yes, cancel</button><button onClick={() => setCancelId("")}>Keep session</button></div> : <button disabled={pending} onClick={() => setCancelId(b.id)}>Cancel booking</button>)}</>}</div></article>)}</div>}
    </section>
    </>}
    <footer className={styles.footer}><span>Mentora · Match minds. Make progress.</span><span>Booking and the learning workspace use saved data. Other screens remain prototypes.</span></footer>
  </div>;
}

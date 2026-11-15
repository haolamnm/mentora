"use client";

import Link from "next/link";
import { FormEvent, PointerEvent, useCallback, useEffect, useRef, useState } from "react";
import { learningApi as api, Booking, Mentor, Point, Revision, Stroke, User, Whiteboard, Workspace } from "@/lib/learning-api";
import styles from "./learning.module.css";

function RevisionView({ revision }: { revision: Revision }) {
  return <section aria-label="Saved revision" className={styles.revision}>
    <div className={styles.row}><h3>Revision suggestions</h3><span>Notes v{revision.source_version} · {revision.provider} / {revision.model}</span></div>
    <p className={styles.muted}>Review these suggestions with your mentor. They are tied to saved notes, not a verified measure of mastery.</p>
    <h4>Concept summary</h4><ul>{revision.content.summary.map((text, i) => <li key={i}>{text}</li>)}</ul>
    <h4>Three-day plan</h4><ol>{revision.content.plan.map(day => <li key={day.day}><strong>Day {day.day}:</strong> {day.task}</li>)}</ol>
    <h4>Check your understanding</h4>{revision.content.quiz.map((item, i) => <details key={i}><summary>{item.question}</summary><ol type="A">{item.choices.map(choice => <li key={choice}>{choice}</li>)}</ol><p>Answer: {item.answer}</p></details>)}
    <h4>Flashcards</h4>{revision.content.flashcards.map((card, i) => <details key={i}><summary>{card.question} <span className={styles.tag}>{card.difficulty}</span></summary><p>{card.answer}</p></details>)}
    <small>Prompt {revision.prompt_version} · source SHA-256 {revision.source_sha256.slice(0, 12)}…</small>
  </section>;
}

export default function LearningPage() {
  const [user, setUser] = useState<User | null>(null);
  const [accounts, setAccounts] = useState<User[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [notes, setNotes] = useState("");
  const [board, setBoard] = useState<Whiteboard>({ strokes: [] });
  const [stroke, setStroke] = useState<Stroke>({ points: [] });
  const drawing = useRef(false);
  const [course, setCourse] = useState("");
  const [goal, setGoal] = useState("");
  const [mentors, setMentors] = useState<Mentor[]>([]);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(true);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const dirty = !!workspace && (notes !== workspace.notes || JSON.stringify(board) !== JSON.stringify(workspace.whiteboard));

  const applyWorkspace = useCallback((value: Workspace) => {
    setWorkspace(value); setNotes(value.notes); setBoard(value.whiteboard);
    setStroke({ points: [] }); drawing.current = false;
    history.replaceState(null, "", `/learn?workspace=${encodeURIComponent(value.id)}`);
  }, []);

  useEffect(() => {
    let alive = true;
    async function load() {
      try {
        const [choices, identity] = await Promise.all([api<User[]>("/demo/accounts").catch(() => []), api<User>("/me").catch(() => null)]);
        if (!alive) return;
        setAccounts(choices); setUser(identity);
        if (identity) {
          const sessions = await api<Booking[]>("/bookings");
          if (!alive) return;
          setBookings(sessions);
          const wid = new URLSearchParams(location.search).get("workspace");
          if (wid) {
            const value = await api<Workspace>(`/workspaces/${encodeURIComponent(wid)}`);
            if (alive) applyWorkspace(value);
          }
        }
      } catch (e) { if (alive) setError((e as Error).message); }
      finally { if (alive) setLoading(false); }
    }
    void load(); return () => { alive = false; };
  }, [applyWorkspace]);

  useEffect(() => {
    if (!dirty) return;
    const guard = (event: BeforeUnloadEvent) => { event.preventDefault(); };
    window.addEventListener("beforeunload", guard);
    return () => window.removeEventListener("beforeunload", guard);
  }, [dirty]);

  async function action(work: () => Promise<void>) {
    setPending(true); setError(""); setNotice("");
    try { await work(); } catch (e) { setError((e as Error).message); }
    finally { setPending(false); }
  }
  const allowDiscard = () => !dirty || window.confirm("Discard your unsaved draft and load the saved version?");
  async function changeAccount(id: string) {
    if (!allowDiscard()) return;
    await action(async () => {
      // Clear private state before changing identity, including on failed refresh.
      setWorkspace(null); setNotes(""); setBoard({ strokes: [] }); setBookings([]); setMentors([]); setSearched(false); setUser(null);
      history.replaceState(null, "", "/learn");
      await api("/demo/login", "POST", { user_id: id });
      setUser(await api<User>("/me")); setBookings(await api<Booking[]>("/bookings"));
    });
  }
  async function open(booking: Booking) {
    if (!allowDiscard()) return;
    await action(async () => {
      const result = await api<{ id: string }>(`/bookings/${booking.id}/workspace`, "POST", {});
      applyWorkspace(await api<Workspace>(`/workspaces/${result.id}`));
    });
  }
  async function search(event: FormEvent) {
    event.preventDefault();
    await action(async () => {
      const result = await api<{ items: Mentor[] }>(`/mentors?${new URLSearchParams({ course, goal })}`);
      setMentors(result.items); setSearched(true);
    });
  }
  async function changeConsent(allowed: boolean) {
    if (!workspace || !user) return;
    const previousConsent = !!workspace.consents[user.id];
    setWorkspace(previous => previous ? { ...previous, consents: { ...previous.consents, [user.id]: allowed } } : previous);
    await action(async () => {
      try {
        const result = await api<{ consents: Record<string, boolean> }>(`/workspaces/${workspace.id}/ai-consent`, "PUT", { allowed });
        setWorkspace(previous => previous ? { ...previous, consents: result.consents } : previous);
        setNotice(allowed ? "Your AI consent is saved." : "Your AI consent is revoked.");
      } catch (error) {
        setWorkspace(previous => previous ? { ...previous, consents: { ...previous.consents, [user.id]: previousConsent } } : previous);
        throw error;
      }
    });
  }
  function point(event: PointerEvent<SVGSVGElement>): Point {
    const box = event.currentTarget.getBoundingClientRect();
    return { x: Math.max(0, Math.min(1, (event.clientX-box.left)/box.width)), y: Math.max(0, Math.min(1, (event.clientY-box.top)/box.height)) };
  }
  function startStroke(event: PointerEvent<SVGSVGElement>) {
    if (pending || workspace?.completed_at || board.strokes.length >= 100) return;
    event.preventDefault(); event.currentTarget.setPointerCapture(event.pointerId); drawing.current = true; setStroke({ points: [point(event)] });
  }
  function moveStroke(event: PointerEvent<SVGSVGElement>) {
    if (!drawing.current) return;
    const value = point(event); setStroke(previous => ({ points: [...previous.points, value].slice(0, 500) }));
  }
  function finishStroke() {
    if (!drawing.current) return;
    drawing.current = false;
    if (stroke.points.length) setBoard(previous => ({ strokes: [...previous.strokes, stroke] }));
    setStroke({ points: [] });
  }

  return <div className={styles.page}>
    <header className={styles.header}><div><p className={styles.eyebrow}>MENTORA / LEARNING</p><h1>Meet. Learn.<br /><em>Keep the progress.</em></h1><p>Find a mentor, open your booked session, and turn saved notes into revision.</p></div>
      {!!accounts.length && <label className={styles.account}>Local demo account<select aria-label="Local demo account" value={user?.id || ""} disabled={pending || loading} onChange={event => void changeAccount(event.target.value)}><option value="" disabled>Select an account</option>{accounts.map(account => <option key={account.id} value={account.id}>{account.name} · {account.role}</option>)}</select><small>Synthetic identities; Google sign-in belongs to the authentication lane.</small></label>}
    </header>
    <div aria-live="polite">{error && <p role="alert" className={styles.error}>{error}</p>}{notice && <p role="status" className={styles.notice}>{notice}</p>}</div>
    {loading ? <p>Loading your sessions…</p> : !user ? <section><h2>Sign in to continue</h2><p>{accounts.length ? "Select a local demo account above to rehearse the saved learning journey." : "Sign in through your team's authentication flow, then return here."}</p></section> : <>
      <p className={styles.identity}>Signed in as <strong>{user.name}</strong> · <Link href="/booking">Manage bookings ↗</Link></p>
      <section aria-label="Mentor discovery"><p className={styles.eyebrow}>01 / FIND YOUR MENTOR</p><h2>A match you can understand.</h2><form onSubmit={event => void search(event)} className={styles.search}><label>Course<input value={course} maxLength={100} placeholder="e.g. CS162" onChange={event => setCourse(event.target.value)} /></label><label>Your learning goal<input value={goal} maxLength={500} placeholder="e.g. AVL tree rotations" onChange={event => setGoal(event.target.value)} /></label><button disabled={pending}>Find mentors</button></form>
        {searched && !mentors.length && <p>No matching published profiles. Try a different course or ask a mentor to publish their profile.</p>}
        <div className={styles.mentors}>{mentors.map(mentor => <article key={mentor.user_id}><div className={styles.row}><h3>{mentor.name}</h3><span>{mentor.available_slots} available slots</span></div><p>{mentor.bio}</p><p className={styles.muted}>{mentor.courses.join(" · ")} · Credentials not verified by this service.</p><details><summary>{mentor.match.score} relevance points · See why</summary><p>{mentor.match.label}. Course: {mentor.match.signals.course_points}; goal terms: {mentor.match.signals.goal_points}; availability: {mentor.match.signals.availability_points}. Matching terms: {mentor.match.matched_terms.join(", ") || "none"}.</p></details><Link href={`/booking?mentor=${encodeURIComponent(mentor.user_id)}`}>Choose a time with {mentor.name} →</Link></article>)}</div>
      </section>
      <section aria-label="Your sessions"><p className={styles.eyebrow}>02 / YOUR BOOKED SESSIONS</p><h2>Pick up where you left off.</h2>{!bookings.some(booking => booking.status === "confirmed") && <p>No confirmed sessions yet. <Link href="/booking">Book a session</Link> to open a private workspace.</p>}
        <div className={styles.sessions}>{bookings.filter(booking => booking.status === "confirmed").map(booking => <button key={booking.id} disabled={pending} aria-pressed={workspace?.booking_id === booking.id} onClick={() => void open(booking)}><strong>{booking.topic}</strong><span>{user.role === "mentor" ? booking.learner_name : booking.mentor_name}</span></button>)}</div>
      </section>
      {workspace && <section aria-label="Study workspace"><div className={styles.row}><div><p className={styles.eyebrow}>03 / PRIVATE WORKSPACE</p><h2>{workspace.topic}</h2></div><span>{workspace.completed_at ? "Session completed" : "In progress"} · Notes v{workspace.current_version}</span></div>
        {workspace.study_brief && <p className={styles.brief}>Study brief: {workspace.study_brief}</p>}
        <p className={styles.muted}>Versioned notes and whiteboard snapshots. Refresh to receive your partner’s saved changes; simultaneous live editing and calls are not part of this view.</p>
        <div className={styles.workspace}><label>Shared notes<textarea aria-label="Shared notes" rows={12} value={notes} maxLength={12000} disabled={pending || !!workspace.completed_at} onChange={event => setNotes(event.target.value)} /><small>{notes.length}/12000 characters · text/code/LaTeX source is saved as text.</small></label>
          <div><div className={styles.row}><h3>Whiteboard snapshot</h3><button disabled={pending || !!workspace.completed_at} onClick={() => setBoard({ strokes: [] })}>Clear board</button></div><svg aria-label="Whiteboard drawing area" role="img" viewBox="0 0 600 360" className={styles.board} onPointerDown={startStroke} onPointerMove={moveStroke} onPointerUp={finishStroke} onPointerCancel={finishStroke}>{[...board.strokes, stroke].map((line, i) => <polyline key={i} fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" points={line.points.map(p => `${p.x*600},${p.y*360}`).join(" ")} />)}</svg><p className={styles.muted}>Draw with a pointer, or use the shared notes with a keyboard. {board.strokes.length}/100 strokes.</p></div>
        </div>
        <div className={styles.actions}><button disabled={pending || !dirty || !!workspace.completed_at} onClick={() => void action(async () => { applyWorkspace(await api<Workspace>(`/workspaces/${workspace.id}/notes`, "PUT", { expected_version: workspace.current_version, notes, whiteboard: board })); setNotice("Notes and whiteboard saved."); })}>Save notes & board</button><button disabled={pending} onClick={() => { if (allowDiscard()) void action(async () => { applyWorkspace(await api<Workspace>(`/workspaces/${workspace.id}`)); setNotice("Loaded the latest saved workspace."); }); }}>Refresh saved workspace</button><span className={styles.muted}>{dirty ? "Unsaved draft — save before completing" : "Saved version loaded"}</span></div>
        {!workspace.completed_at && <button className={styles.primary} disabled={pending || dirty || workspace.current_version === 0} onClick={() => void action(async () => { applyWorkspace(await api<Workspace>(`/workspaces/${workspace.id}/complete`, "POST", {})); setNotice("Session completed. Your saved notes are preserved."); })}>Complete session</button>}
        <div className={styles.consent}><h3>Meowtor revision</h3><p>Only this saved note version is sent to the configured AI provider. Both participants must opt in. Revoke your consent at any time; previously saved revision assets remain visible to participants.</p><label><input type="checkbox" checked={!!workspace.consents[user.id]} disabled={pending} onChange={event => void changeConsent(event.target.checked)} />I consent to sending the saved notes for revision generation.</label><p className={styles.muted}>{Object.values(workspace.consents).every(Boolean) ? "Both participants have consented." : "Waiting for both participants’ consent. Your partner can open this session using their account."}</p><button className={styles.primary} disabled={pending || !workspace.completed_at || !Object.values(workspace.consents).every(Boolean)} onClick={() => void action(async () => { const revision = await api<Revision>(`/workspaces/${workspace.id}/revisions`, "POST", { request_id: crypto.randomUUID(), source_version: workspace.current_version }); setWorkspace(previous => previous ? { ...previous, revisions: [revision, ...previous.revisions] } : previous); setNotice("Revision suggestions saved. Review them with your mentor."); })}>{pending ? "Working…" : workspace.revisions.length ? "Generate another revision" : "Generate revision"}</button><p className={styles.muted}>Generation requires a configured provider. Failure never undoes session completion or saved notes.</p></div>
        {workspace.revisions.map(revision => <RevisionView key={revision.request_id} revision={revision} />)}
      </section>}
    </>}
    <footer>Mentora / Connected learning core · <Link href="/">Other UI prototypes</Link></footer>
  </div>;
}

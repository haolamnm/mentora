"use client";

/**
 * Session wrap-up (UC-05, S4-24 SCRUM-76). Built only from the final saved notes of a
 * completed session: both participants opt in, then Meowtor suggests a summary, a
 * three-day plan, a quiz and flashcards. Generation failure never undoes completion or
 * the notes; saved suggestions reopen after refresh.
 */
import Link from "next/link";
import { ApiError } from "@/lib/api";
import { useState } from "react";
import NotesPreview from "@/components/study/NotesPreview";
import Whiteboard from "@/components/study/Whiteboard";
import styles from "@/components/study/study.module.css";
import { grotesk } from "@/lib/fonts";
import { partnerOf, sessionWhen, useStudySession } from "@/lib/use-study-session";
import { generateRevision, roomHref, setConsent, type Revision } from "@/lib/workspace-api";

const VN = { timeZone: "Asia/Ho_Chi_Minh" } as const;
const stamp = (iso: string) => new Date(iso).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", ...VN });

function Quiz({ items }: { items: Revision["content"]["quiz"] }) {
  const [picked, setPicked] = useState<Record<number, number>>({});
  return (
    <ol className={styles.quiz}>
      {items.map((item, i) => (
        <li key={i}>
          <p>{item.question}</p>
          <div className={styles.choices} role="group" aria-label={`Answers for question ${i + 1}`}>
            {item.choices.map((choice, c) => {
              const chosen = picked[i] === c;
              const reveal = picked[i] !== undefined;
              const mark = reveal && c === item.correct_index ? styles.right : chosen ? styles.wrong : "";
              return <button key={c} type="button" aria-pressed={chosen} className={mark} onClick={() => setPicked(p => ({ ...p, [i]: c }))}>{choice}</button>;
            })}
          </div>
          {picked[i] !== undefined && <p className={styles.answer} role="status">{picked[i] === item.correct_index ? "Correct. " : "Not quite. "}{item.answer}</p>}
        </li>
      ))}
    </ol>
  );
}

function Flashcards({ cards }: { cards: Revision["content"]["flashcards"] }) {
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const card = cards[index];
  if (!card) return null;
  const go = (step: number) => { setIndex(i => (i + step + cards.length) % cards.length); setFlipped(false); };
  return (
    <div className={styles.flash}>
      <button type="button" className={`${styles.card} ${flipped ? styles.flipped : ""}`} onClick={() => setFlipped(f => !f)} aria-label={flipped ? "Show question" : "Show answer"} data-testid="flashcard">
        <small>{flipped ? "Answer" : "Question"} · {card.difficulty}</small>
        <span>{flipped ? card.answer : card.question}</span>
        <em>{flipped ? "Tap to see the question" : "Tap to reveal the answer"}</em>
      </button>
      <div className={styles.flashNav}>
        <button type="button" onClick={() => go(-1)} disabled={cards.length < 2}>Previous</button>
        <span>Card {index + 1} of {cards.length}</span>
        <button type="button" onClick={() => go(1)} disabled={cards.length < 2}>Next</button>
      </div>
    </div>
  );
}

function RevisionView({ revision }: { revision: Revision }) {
  const c = revision.content;
  return (
    <section className={styles.revision} aria-labelledby={`rev-${revision.request_id}`} data-testid="revision">
      <header>
        <h2 id={`rev-${revision.request_id}`}>Revision suggestions</h2>
        <p>From saved notes v{revision.source_version} · {revision.provider} / {revision.model} · {stamp(revision.created_at)}</p>
        <p className={styles.muted}>Suggestions to review with your mentor, not a measure of what you have mastered.</p>
      </header>
      <div className={styles.revGrid}>
        <div>
          <h3>Key ideas</h3>
          <ul className={styles.summary}>{c.summary.map((text, i) => <li key={i}>{text}</li>)}</ul>
          <h3>Three-day plan</h3>
          <ol className={styles.plan}>{c.plan.map(day => <li key={day.day}><strong>Day {day.day}</strong><span>{day.task}</span></li>)}</ol>
        </div>
        <div>
          <h3>Flashcards</h3>
          <Flashcards cards={c.flashcards} />
          <h3>Check your understanding</h3>
          <Quiz items={c.quiz} />
        </div>
      </div>
    </section>
  );
}

export default function WrapUpPage() {
  const { user, workspace: ws, booking, status, error: loadError, setWorkspace } = useStudySession("/post-session");
  const [busy, setBusy] = useState<"" | "consent" | "generate">("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [passcode, setPasscode] = useState("");
  const [locked, setLocked] = useState(false);
  const [failure, setFailure] = useState<{ message: string; requestId: string } | null>(null);

  if (status === "loading") return <div className={`${styles.wrap} ${grotesk.className}`}><p className={styles.loading} aria-busy="true">Loading the wrap-up…</p></div>;
  if (status === "error" || !ws || !user) {
    return (
      <div className={`${styles.wrap} ${grotesk.className}`}>
        <div className={styles.missing} role="alert" data-testid="room-error">
          <h1>This wrap-up can&rsquo;t be opened</h1>
          <p>{loadError || "Workspace not found."}</p>
          <Link className={styles.primary} href="/learn">Back to your sessions</Link>
        </div>
      </div>
    );
  }

  const partner = partnerOf(user, booking);
  const partnerId = user.id === ws.learner_id ? ws.mentor_id : ws.learner_id;
  const mine = !!ws.consents[user.id];
  const theirs = !!ws.consents[partnerId];
  const ready = !!ws.completed_at && mine && theirs;
  const [latest, ...earlier] = ws.revisions;

  async function consent(allowed: boolean) {
    if (!ws) return;
    setBusy("consent"); setError(""); setNotice("");
    const before = ws;
    // Show the choice at once; undo it if the server refuses.
    setWorkspace({ ...ws, consents: { ...ws.consents, [user!.id]: allowed } });
    try {
      const result = await setConsent(ws.id, allowed);
      setWorkspace({ ...before, consents: result.consents });
      setNotice(allowed ? "You agreed to send the saved notes to Meowtor." : "You withdrew your agreement. Saved suggestions stay visible.");
    } catch (e) { setWorkspace(before); setError((e as Error).message); }
    finally { setBusy(""); }
  }

  async function generate() {
    if (!ws) return;
    const requestId = crypto.randomUUID();
    setBusy("generate"); setError(""); setNotice(""); setFailure(null);
    try {
      const revision = await generateRevision(ws, requestId, passcode);
      setPasscode("");
      setWorkspace({ ...ws, revisions: [revision, ...ws.revisions.filter(r => r.request_id !== revision.request_id)] });
      setNotice("Revision suggestions saved. They stay here after refresh.");
    } catch (e) {
      if (e instanceof ApiError && e.code === "demo_passcode_required") {
        setLocked(true);
        setPasscode("");
        setError(e.message);
      } else setFailure({ message: (e as Error).message, requestId });
    }
    finally { setBusy(""); }
  }

  return (
    <div className={`${styles.wrap} ${grotesk.className}`}>
      <div className={styles.wrapInner}>
        <Link href={roomHref(ws.id)} className={styles.back}>← Back to the study room</Link>
        <header className={styles.wrapHead}>
          <div>
            <h1>Wrap-up: {ws.topic}</h1>
            <p>with <strong>{partner.name}</strong>{booking && <> · {sessionWhen(booking)}</>}</p>
          </div>
          <span className={ws.completed_at ? styles.doneChip : styles.openChip} data-testid="wrap-state">
            {ws.completed_at ? `Completed ${stamp(ws.completed_at)}` : "Session still open"}
          </span>
        </header>

        <div aria-live="polite">
          {error && (
            <div role="alert" className={styles.error}>
              <span>{error} Your notes and the completed session are safe.</span>
            </div>
          )}
          {notice && <div role="status" className={styles.success}>{notice}</div>}
        </div>

        {!ws.completed_at && (
          <div className={styles.banner}>
            <span><strong>End the session in the study room first.</strong> The wrap-up is built from the final saved notes.</span>
            <Link href={roomHref(ws.id)}>Go to the study room</Link>
          </div>
        )}

        <div className={styles.wrapGrid}>
          <section className={styles.pane} aria-labelledby="final-notes">
            <div className={styles.paneHead}><h2 id="final-notes">Final notes</h2><span className={styles.muted}>Version {ws.current_version}</span></div>
            <div className={styles.previewBox}><NotesPreview text={ws.notes} /></div>
            {ws.whiteboard.elements.length > 0 && <>
              <h3 className={styles.subhead}>Whiteboard</h3>
              <Whiteboard board={ws.whiteboard} readOnly onChange={() => undefined} />
            </>}
          </section>

          <section className={`${styles.pane} ${styles.meowtor}`} aria-labelledby="meowtor-title">
            <h2 id="meowtor-title">Turn these notes into revision</h2>
            <p>Meowtor reads only the saved notes (version {ws.current_version}) and suggests key ideas, a three-day plan, flashcards and a short quiz. Nothing is sent until both of you agree.</p>
            <label className={styles.consent}>
              <input type="checkbox" checked={mine} disabled={!!busy} onChange={e => void consent(e.target.checked)} />
              <span>I agree to send the saved notes to Meowtor</span>
            </label>
            <ul className={styles.consents} data-testid="consents">
              <li className={mine ? styles.yes : undefined}>{mine ? "✓" : "○"} You {mine ? "agreed" : "have not agreed yet"}</li>
              <li className={theirs ? styles.yes : undefined}>{theirs ? "✓" : "○"} {partner.name} {theirs ? "agreed" : "has not agreed yet"}</li>
            </ul>
            {locked && <label className={styles.consent}>
              Team passcode
              <input type="password" autoComplete="off" value={passcode} disabled={!!busy}
                onChange={event => setPasscode(event.target.value)} />
            </label>}
            <button type="button" className={styles.primary} disabled={(locked && !passcode) || !ready || !!busy} onClick={() => void generate()}>
              {busy === "generate" ? "Meowtor is reading your notes…" : latest ? "Generate again" : "Generate revision"}
            </button>
            <p className={styles.small}>
              {!ws.completed_at ? "Available after the session ends." : !(mine && theirs) ? `Waiting for ${!mine ? "your" : `${partner.name}’s`} agreement. They can agree from this page on their account.` : "If it fails, try again: your notes and the completed session are never lost."}
            </p>
          </section>
        </div>

        {failure && (
          <section role="alert" aria-label="Revision failed" className={styles.failure} data-testid="wrap-error">
            <h3>Meowtor could not finish this revision</h3>
            <p>{failure.message}</p>
            <p>Nothing from this attempt was saved. Your notes (v{ws.current_version}) and the completed session are unchanged. Retrying sends a new request; the failed one (ID {failure.requestId.slice(0, 8)}…) is not replayed.</p>
            <button type="button" className={styles.primary} disabled={!ready || !!busy} onClick={() => void generate()}>{busy === "generate" ? "Meowtor is reading your notes…" : "Retry revision"}</button>
            <details>
              <summary>Study without AI: your saved notes</summary>
              <p className={styles.muted}>This is your own text, not AI output.</p>
              <pre>{ws.notes}</pre>
            </details>
          </section>
        )}

        {ws.completed_at && user.role === "learner" && (
          <div className={styles.banner} data-testid="rate-session">
            <span><strong>How did it go?</strong> Rate clarity, patience and punctuality. It takes a minute and helps the next learner.</span>
            <Link href={`/reviews?booking=${encodeURIComponent(ws.booking_id)}`}>Rate this session</Link>
          </div>
        )}

        {latest ? <RevisionView revision={latest} /> : ws.completed_at && (
          <p className={styles.noRevision} data-testid="no-revision">No suggestions yet. When both of you agree, generate them above.</p>
        )}
        {earlier.length > 0 && (
          <details className={styles.earlier}>
            <summary>Earlier suggestions ({earlier.length})</summary>
            {earlier.map(r => <RevisionView key={r.request_id} revision={r} />)}
          </details>
        )}
      </div>
    </div>
  );
}

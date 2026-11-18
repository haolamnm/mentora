"use client";

/**
 * Pre-session brief (FG5-1, from PR #70). The learner writes what they want from the
 * session; the mentor reads it. A 404 on read means "no brief yet". Saving never calls AI.
 */
import { FormEvent, useEffect, useState } from "react";
import styles from "./study.module.css";
import { readBrief, saveBrief, type SessionBrief } from "@/lib/learning-api";

const EMPTY = { goal: "", background: "", stuck_points: "" };

export default function SessionBriefPanel({ bookingId, canEdit, onSaved }: { bookingId: string; canEdit: boolean; onSaved: (message: string) => void }) {
  const [brief, setBrief] = useState<SessionBrief | null>(null);
  const [draft, setDraft] = useState(EMPTY);
  const [loaded, setLoaded] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    readBrief(bookingId)
      .then(value => { if (alive) { setBrief(value); setDraft({ goal: value.goal, background: value.background, stuck_points: value.stuck_points }); } })
      .catch(() => { if (alive) { setBrief(null); setDraft(EMPTY); } })
      .finally(() => { if (alive) setLoaded(true); });
    return () => { alive = false; };
  }, [bookingId]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true); setError("");
    try { setBrief(await saveBrief(bookingId, draft)); onSaved("Pre-session brief saved."); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  if (!loaded) return null;
  const changed = !brief || draft.goal !== brief.goal || draft.background !== brief.background || draft.stuck_points !== brief.stuck_points;

  return (
    <details className={styles.briefPanel} open={canEdit ? !brief : !!brief}>
      <summary>
        <span>Pre-session brief</span>
        <span className={styles.muted}>{brief ? `Goal: ${brief.goal}` : canEdit ? "Tell your mentor what you need" : "Not written yet"}</span>
      </summary>
      <section aria-label="Pre-session brief">
        {canEdit ? (
          <form onSubmit={e => void submit(e)} className={styles.briefForm}>
            <label>What do you want to get out of this session?
              <input aria-label="Brief goal" required maxLength={500} value={draft.goal} onChange={e => setDraft({ ...draft, goal: e.target.value })} />
            </label>
            <label>What do you already know?
              <textarea aria-label="Brief background" rows={2} maxLength={1000} value={draft.background} onChange={e => setDraft({ ...draft, background: e.target.value })} />
            </label>
            <label>Where are you stuck?
              <textarea aria-label="Brief stuck points" rows={2} maxLength={1000} value={draft.stuck_points} onChange={e => setDraft({ ...draft, stuck_points: e.target.value })} />
            </label>
            <div className={styles.briefActions}>
              <button type="submit" disabled={busy || !draft.goal.trim() || !changed}>{busy ? "Saving…" : brief ? "Update brief" : "Save brief"}</button>
              <small className={styles.muted}>Your mentor sees this before the session. Saving never calls AI.</small>
            </div>
            {error && <p role="alert" className={styles.warn}>{error}</p>}
          </form>
        ) : brief ? (
          <dl className={styles.briefRead}>
            <dt>Goal</dt><dd>{brief.goal}</dd>
            {brief.background && <><dt>Already knows</dt><dd>{brief.background}</dd></>}
            {brief.stuck_points && <><dt>Stuck on</dt><dd>{brief.stuck_points}</dd></>}
          </dl>
        ) : <p className={styles.muted}>The learner has not written a brief for this session.</p>}
      </section>
    </details>
  );
}

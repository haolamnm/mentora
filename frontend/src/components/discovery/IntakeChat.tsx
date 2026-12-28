"use client";

/**
 * Meowtor restates why the learner is stuck and searches once they approve it.
 * "Skip" keeps the learner's own words. Nothing is stored.
 */
import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import styles from "./intake-chat.module.css";
import { api, ApiError } from "@/lib/api";

type Turn = { role: "learner" | "meowtor"; text: string };
type Reply = { reply: string; ready: boolean; goal: string };

export default function IntakeChat({ seed, onNeed }: { seed: string; onNeed: (goal: string) => void }) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [text, setText] = useState("");
  const [passcode, setPasscode] = useState("");
  const [needsPasscode, setNeedsPasscode] = useState(false);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [draft, setDraft] = useState(""); // Meowtor's restatement, waiting for approval
  const [error, setError] = useState("");

  const ask = useCallback(async (next: Turn[], code: string) => {
    setBusy(true); setError(""); setTurns(next); setText("");
    try {
      const answer = await api<Reply>("/intake/chat", "POST", { messages: next }, code ? { "x-demo-passcode": code } : undefined);
      setTurns([...next, { role: "meowtor", text: answer.ready ? `✓ ${answer.goal}` : answer.reply }]);
      if (answer.goal) setDraft(answer.goal);
      if (answer.ready) { setDone(true); onNeed(answer.goal); }
    } catch (e) {
      if ((e as ApiError).code === "demo_passcode_required") setNeedsPasscode(true);
      setError((e as Error).message);
    } finally { setBusy(false); }
  }, [onNeed]);

  // Send the typed need once; the parent remounts this for a new one.
  const sent = useRef(false);
  useEffect(() => {
    if (!seed || sent.current) return;
    sent.current = true;
    void Promise.resolve().then(() => ask([{ role: "learner", text: seed.slice(0, 1000) }], ""));
  }, [seed, ask]);

  if (!seed || done && !turns.length) return null;

  function send(event: FormEvent) {
    event.preventDefault();
    // A failed turn is replaced, so the chat never grows past one follow-up.
    const kept = turns[turns.length - 1]?.role === "learner" ? turns.slice(0, -1) : turns;
    const next: Turn[] = [...kept, { role: "learner", text: text.trim() || seed.slice(0, 1000) }];
    // The server takes at most 8 turns: keep the first message and the latest ones.
    void ask(next.length > 8 ? [next[0], ...next.slice(-7)] : next, passcode);
  }

  function confirm() {
    setDone(true);
    setTurns([...turns, { role: "meowtor", text: `✓ ${draft}` }]);
    onNeed(draft);
  }

  return (
    <section className={styles.chat} aria-label="Chat with Meowtor">
      <strong>Meowtor</strong>
      <ul aria-live="polite">
        {turns.map((turn, i) => <li key={i} data-role={turn.role}>{turn.text}</li>)}
        {busy && <li data-role="meowtor">…</li>}
      </ul>
      {!done && (
        <form onSubmit={send}>
          <input aria-label="Reply to Meowtor" maxLength={1000} placeholder={draft ? "Say yes, or correct it" : "Reply, or skip"} value={text} onChange={e => setText(e.target.value)} />
          <button type="submit" disabled={busy || !text.trim() && !error}>{error && !text.trim() ? "Retry" : "Send"}</button>
          {draft && <button type="button" disabled={busy} onClick={confirm}>Confirm</button>}
          <button type="button" className={styles.skip} onClick={() => { setDone(true); setTurns([]); }}>Skip</button>
        </form>
      )}
      {needsPasscode && !done && <input aria-label="Team passcode" type="password" placeholder="Team passcode" value={passcode} onChange={e => setPasscode(e.target.value)} />}
      {error && !done && <p role="alert">{error}</p>}
      <small>Your words are sent to an AI service. Skip searches with them as written.</small>
    </section>
  );
}

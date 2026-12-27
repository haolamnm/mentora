"use client";

/**
 * Study room (UC-04, S4-23 SCRUM-75): one private room per booked session, opened from
 * "Your sessions" or the booking confirmation. Shared notes (Markdown, code, LaTeX
 * source) and a whiteboard are saved together as versions through the learning API.
 * It checks for the partner's saves every few seconds; it is not live co-editing and
 * has no audio or video.
 *
 * Focus room (Tri's review, 17 Nov): the room is its own space without the app navbar.
 * Each pane can be expanded, and live presence (lib/focus-presence) shows where the
 * partner is looking. "Follow" makes your view track theirs: pane, notes tab and scroll.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import NotesPreview from "@/components/study/NotesPreview";
import SessionBriefPanel from "@/components/study/SessionBriefPanel";
import Whiteboard from "@/components/study/Whiteboard";
import styles from "@/components/study/study.module.css";
import { grotesk } from "@/lib/fonts";
import { joinFocusRoom, whereText, type FocusState, type Layout, type Pane, type Presence, type PresenceMode } from "@/lib/focus-presence";
import { partnerOf, sessionWhen, useStudySession } from "@/lib/use-study-session";
import {
  EMPTY_BOARD, NOTES_LIMIT, POLL_MS, checkForChanges, completeWorkspace, getWorkspace, isStale, listVersions, saveWorkspace, wrapUpHref,
  type Whiteboard as Board, type Workspace, type WorkspaceHistory,
} from "@/lib/workspace-api";

type Conflict = { latest: Workspace; notes: string; board: Board };
const same = (a: Board, b: Board) => JSON.stringify(a) === JSON.stringify(b);
const when = (iso: string) =>
  new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Ho_Chi_Minh" }).format(new Date(iso));

export default function StudyRoomPage() {
  const router = useRouter();
  const { user, workspace: loaded, booking, status, error: loadError, setWorkspace } = useStudySession("/study-room");
  const [ws, setWs] = useState<Workspace | null>(null);
  const [notes, setNotes] = useState("");
  const [board, setBoard] = useState<Board>(EMPTY_BOARD);
  const [tab, setTab] = useState<"write" | "preview">("write");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [remote, setRemote] = useState<number | null>(null);
  const [conflict, setConflict] = useState<Conflict | null>(null);
  const [leftover, setLeftover] = useState("");
  const [askComplete, setAskComplete] = useState(false);
  // Focus room: layout, presence and follow.
  const [layout, setLayout] = useState<Layout>("split");
  const [pane, setPane] = useState<Pane>("notes");
  const [scroll, setScroll] = useState(0);
  const [away, setAway] = useState(false);
  const [peers, setPeers] = useState<FocusState[]>([]);
  const [mode, setMode] = useState<PresenceMode | null>(null);
  const [following, setFollowing] = useState(false);
  const presence = useRef<Presence | null>(null);
  const notesBox = useRef<HTMLElement | null>(null);
  const [history, setHistory] = useState<WorkspaceHistory | null>(null);
  const [historyError, setHistoryError] = useState("");
  const wsId = ws?.id;
  const wsVersion = ws?.current_version;

  const apply = useCallback((next: Workspace) => {
    setWs(next); setWorkspace(next); setNotes(next.notes); setBoard(next.whiteboard); setRemote(null);
  }, [setWorkspace]);

  // First load from the shared hook.
  const started = useRef(false);
  useEffect(() => {
    if (loaded && !started.current) { started.current = true; Promise.resolve().then(() => apply(loaded)); }
  }, [loaded, apply]);

  const dirty = !!ws && (notes !== ws.notes || !same(board, ws.whiteboard));
  const readOnly = !!ws?.completed_at || busy;
  const partner = partnerOf(user, booking);
  const partnerFirst = partner.name.replace(/\s*\(.*\)$/, "").split(" ")[0];

  // Warn before leaving with unsaved work.
  useEffect(() => {
    if (!dirty) return;
    const guard = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener("beforeunload", guard);
    return () => window.removeEventListener("beforeunload", guard);
  }, [dirty]);

  // Polling: load the partner's save when you have nothing unsaved, otherwise offer it.
  useEffect(() => {
    if (!ws || ws.completed_at) return;
    let alive = true;
    const timer = setInterval(async () => {
      try {
        const state = await checkForChanges(ws.id, ws.current_version);
        if (!alive || (!state.changed && !state.completed_at)) return;
        if (!dirty) {
          const latest = state.snapshot ?? await getWorkspace(ws.id);
          if (!alive) return;
          apply(latest);
          setNotice(latest.completed_at ? "The session was completed. Notes are now read-only." : `Loaded the newest saved version (v${latest.current_version}).`);
        } else if (state.current_version !== ws.current_version) setRemote(state.current_version);
      } catch { /* the next tick retries; a save shows real errors */ }
    }, POLL_MS);
    return () => { alive = false; clearInterval(timer); };
  }, [ws, dirty, apply]);

  // Join the room's presence channel once the room is open.
  const roomId = ws?.id;
  const userId = user?.id;
  const myName = (user?.name ?? "").replace(/\s*\(.*\)$/, "").split(" ")[0];
  const myRole = user?.role ?? "";
  useEffect(() => {
    if (!roomId || !userId) return;
    const room = joinFocusRoom(roomId, userId, setPeers);
    presence.current = room;
    Promise.resolve().then(() => setMode(room.mode));
    const onVisible = () => setAway(document.visibilityState === "hidden");
    document.addEventListener("visibilitychange", onVisible);
    return () => { document.removeEventListener("visibilitychange", onVisible); room.close(); presence.current = null; };
  }, [roomId, userId]);

  // Share where I am whenever it changes.
  useEffect(() => {
    if (!userId || !mode) return;
    presence.current?.update({ id: userId, name: myName, role: myRole, pane, layout, tab, scroll, away, at: Date.now() });
  }, [userId, myName, myRole, mode, pane, layout, tab, scroll, away]);

  // Follow: mirror the partner's pane, notes tab and scroll.
  const partnerHere = peers.find(p => p.id !== userId) ?? null;
  useEffect(() => {
    if (!following || !partnerHere) return;
    Promise.resolve().then(() => {
      setLayout(partnerHere.layout); setPane(partnerHere.pane);
      if (!ws?.completed_at) setTab(partnerHere.tab);
      requestAnimationFrame(() => {
        const box = notesBox.current;
        if (box) box.scrollTop = partnerHere.scroll * Math.max(0, box.scrollHeight - box.clientHeight);
      });
    });
  }, [following, partnerHere, ws?.completed_at]);

  /** A change you make yourself: stops following, so the partner's view doesn't pull you back. */
  function choose(next: { layout?: Layout; pane?: Pane; tab?: "write" | "preview" }) {
    if (following) { setFollowing(false); setNotice("You stopped following. Your view is your own again."); }
    if (next.layout) setLayout(next.layout);
    if (next.pane) setPane(next.pane);
    if (next.tab) setTab(next.tab);
  }
  function onNotesScroll(event: React.UIEvent<HTMLElement>) {
    const el = event.currentTarget;
    const range = el.scrollHeight - el.clientHeight;
    setScroll(range > 0 ? Math.round((el.scrollTop / range) * 100) / 100 : 0);
  }
  // Version history: saved versions, newest first (SCRUM-75 acceptance).
  useEffect(() => {
    if (!wsId) return;
    let alive = true;
    listVersions(wsId)
      .then(data => { if (alive) { setHistory(data); setHistoryError(""); } })
      .catch(() => { if (alive) setHistoryError("Version history is unavailable right now."); });
    return () => { alive = false; };
  }, [wsId, wsVersion]);

  async function run(work: () => Promise<void>) {
    setBusy(true); setError(""); setNotice("");
    try { await work(); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  const save = useCallback((base?: Workspace) => run(async () => {
    if (!ws) return;
    try {
      const saved = await saveWorkspace(base ?? ws, notes, board);
      apply(saved); setConflict(null);
      setNotice(`Saved as version ${saved.current_version}.`);
    } catch (e) {
      if (!isStale(e)) throw e;
      // Someone saved first: keep this draft and show both choices.
      setConflict({ latest: await getWorkspace(ws.id), notes, board });
    }
  }), [ws, notes, board, apply]);

  // Ctrl/Cmd + S saves.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "s") {
        event.preventDefault();
        if (dirty && !readOnly && !conflict) void save();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [dirty, readOnly, conflict, save]);

  function loadTheirs() {
    if (!conflict) return;
    setLeftover(conflict.notes);
    apply(conflict.latest); setConflict(null);
    setNotice(`Loaded version ${conflict.latest.current_version}. Your draft is kept below so you can copy what you need.`);
  }

  async function refreshLatest() {
    if (!ws) return;
    if (dirty && !window.confirm("Load the newest saved version? Your unsaved notes will be copied below the editor. Unsaved drawing on the board will be replaced.")) return;
    await run(async () => {
      const latest = await getWorkspace(ws.id);
      if (dirty) setLeftover(notes);
      apply(latest); setNotice(`Loaded version ${latest.current_version}.`);
    });
  }

  function complete() {
    if (!ws) return;
    return run(async () => {
      await completeWorkspace(ws.id);
      router.push(wrapUpHref(ws.id));
    });
  }

  if (status === "loading" || (status === "ready" && !ws)) {
    return <div className={`${styles.room} ${grotesk.className}`}><p className={styles.loading} aria-busy="true">Opening your study room…</p></div>;
  }
  if (status === "error" || !ws || !user) {
    return (
      <div className={`${styles.room} ${grotesk.className}`}>
        <div className={styles.missing} role="alert" data-testid="room-error">
          <h1>This study room can&rsquo;t be opened</h1>
          <p>{loadError || "Workspace not found."}</p>
          <p className={styles.muted}>Only the learner and mentor of a confirmed session can open its room.</p>
          <Link className={styles.primary} href="/learn">Back to your sessions</Link>
        </div>
      </div>
    );
  }

  const state = ws.completed_at ? "Completed" : dirty ? "Unsaved changes" : ws.current_version ? `Saved · version ${ws.current_version}` : "Nothing saved yet";

  return (
    <div className={`${styles.room} ${grotesk.className}`}>
      <header className={styles.bar}>
        <Link href="/learn" className={styles.back}>← Your sessions</Link>
        <div className={styles.title}>
          <h1>{ws.topic}</h1>
          <p>with <strong>{partner.name}</strong> ({partner.role}){booking && <> · {sessionWhen(booking)}</>}</p>
        </div>
        <div className={styles.barActions}>
          <span className={`${styles.saveState} ${dirty ? styles.unsaved : ""}`} data-testid="save-state">{state}</span>
          {!ws.completed_at && (
            <button type="button" className={styles.primary} disabled={busy || !dirty || !!conflict} onClick={() => void save()}>
              {busy ? "Saving…" : "Save"}
            </button>
          )}
          {ws.completed_at
            ? <Link className={styles.primary} href={wrapUpHref(ws.id)}>Open wrap-up</Link>
            : <button type="button" className={styles.secondary} disabled={busy} onClick={() => setAskComplete(true)}>End session</button>}
        </div>
      </header>

      <div className={styles.presence} data-testid="presence">
        <span className={`${styles.dot} ${partnerHere && !partnerHere.away ? styles.here : ""}`} aria-hidden="true" />
        <span data-testid="partner-where">{partnerHere ? whereText(partnerHere) : `${partnerFirst} hasn\u2019t opened the room yet`}</span>
        {partnerHere && !ws.completed_at && (
          <button type="button" aria-pressed={following} onClick={() => {
            if (following) { setFollowing(false); setNotice(""); }
            else { setFollowing(true); setNotice(`Following ${partnerFirst}. Your view moves with theirs until you change it.`); }
          }}>{following ? `Stop following ${partnerFirst}` : `Follow ${partnerFirst}`}</button>
        )}
        {mode === "local" && <span className={styles.presenceNote}>Live presence works only between tabs of this browser here.</span>}
      </div>

      <div className={styles.messages} aria-live="polite">
        {error && <div role="alert" className={styles.error}><span>{error}</span><button type="button" onClick={() => void refreshLatest()}>Load latest</button></div>}
        {notice && <div role="status" className={styles.success}>{notice}</div>}
        {remote && !conflict && (
          <div className={styles.banner} data-testid="newer-version">
            <span><strong>A newer version (v{remote}) was saved</strong>, probably by {partnerFirst}. You have unsaved changes, so it was not loaded.</span>
            <button type="button" onClick={() => void refreshLatest()}>Load it</button>
          </div>
        )}
        {conflict && (
          <div className={styles.conflict} role="alert" data-testid="save-conflict">
            <div>
              <strong>Version {conflict.latest.current_version} was saved while you were editing.</strong>
              <span>Your draft is safe. Load their version (your notes stay below to copy from, but your unsaved drawing is replaced), or save yours as the next version. Every version is kept.</span>
            </div>
            <div className={styles.conflictActions}>
              <button type="button" onClick={loadTheirs}>Load their version</button>
              <button type="button" className={styles.primary} disabled={busy} onClick={() => void save(conflict.latest)}>Save mine as v{conflict.latest.current_version + 1}</button>
            </div>
          </div>
        )}
        {askComplete && (
          <div className={styles.banner} role="alertdialog" aria-labelledby="end-title" data-testid="confirm-complete">
            <span id="end-title">{dirty ? <><strong>Save your changes first.</strong> Ending the session makes the notes read-only.</> : ws.current_version === 0 ? <><strong>Save some notes first.</strong> The wrap-up is built from the saved notes.</> : <><strong>End this session for both of you?</strong> Notes and the board become read-only, and you go to the wrap-up.</>}</span>
            <span className={styles.conflictActions}>
              <button type="button" onClick={() => setAskComplete(false)}>Keep working</button>
              {!dirty && ws.current_version > 0 && <button type="button" className={styles.danger} disabled={busy} onClick={() => void complete()}>End session</button>}
            </span>
          </div>
        )}
        {ws.completed_at && <div className={styles.banner}><span><strong>This session is completed.</strong> Notes and the board are read-only.</span><Link href={wrapUpHref(ws.id)}>Open wrap-up</Link></div>}
      </div>

      {ws.study_brief && <p className={styles.brief}><strong>Brief:</strong> {ws.study_brief}</p>}
      <SessionBriefPanel bookingId={ws.booking_id} canEdit={user.role === "learner" && !ws.completed_at} onSaved={message => { setError(""); setNotice(message); }} />

      <main className={`${styles.panes} ${layout !== "split" ? styles.solo : ""}`} data-layout={layout}>
        {layout !== "board" && <section className={`${styles.pane} ${partnerHere?.pane === "notes" && !partnerHere.away ? styles.partnerPane : ""}`}
          onFocusCapture={() => setPane("notes")} onPointerDown={() => setPane("notes")}>
          <div className={styles.paneHead}>
            <h2 id="notes-title">Shared notes{partnerHere?.pane === "notes" && !partnerHere.away && <span className={styles.tag}>{partnerFirst} is here</span>}</h2>
            <div className={styles.paneTools}>
              <div className={styles.tabs} role="tablist" aria-label="Notes view">
                <button role="tab" aria-selected={tab === "write" && !ws.completed_at} onClick={() => choose({ tab: "write", pane: "notes" })} disabled={!!ws.completed_at}>Write</button>
                <button role="tab" aria-selected={tab === "preview" || !!ws.completed_at} onClick={() => choose({ tab: "preview", pane: "notes" })}>Preview</button>
              </div>
              <button type="button" className={styles.expand} onClick={() => choose({ layout: layout === "notes" ? "split" : "notes", pane: "notes" })}>
                {layout === "notes" ? "Show both" : "Expand notes"}
              </button>
            </div>
          </div>
          {tab === "write" && !ws.completed_at ? (
            <>
              <textarea aria-label="Shared notes" className={styles.notes} ref={el => { if (el) notesBox.current = el; }} onScroll={onNotesScroll} value={notes} maxLength={NOTES_LIMIT} readOnly={readOnly}
                placeholder={"# What we covered\n- Balance factor = height(left) − height(right)\n\n```cpp\nNode* rotateRight(Node* y) { … }\n```\n\nInline maths: $O(\\log n)$"}
                onChange={e => setNotes(e.target.value)} />
              <p className={styles.hint}><span>Markdown, code blocks and $LaTeX$ show formatted in Preview.</span><span>{notes.length.toLocaleString()}/{NOTES_LIMIT.toLocaleString()}</span></p>
            </>
          ) : <div className={styles.previewBox} data-testid="notes-preview" ref={el => { if (el) notesBox.current = el; }} onScroll={onNotesScroll}><NotesPreview text={notes} /></div>}
          {leftover && (
            <details className={styles.leftover} open>
              <summary>Your earlier draft (not saved)</summary>
              <textarea aria-label="Your earlier draft" readOnly value={leftover} rows={6} />
              <button type="button" onClick={() => setLeftover("")}>Dismiss</button>
            </details>
          )}
        </section>}

        {layout !== "notes" && <section className={`${styles.pane} ${partnerHere?.pane === "board" && !partnerHere.away ? styles.partnerPane : ""}`} aria-labelledby="board-title"
          onFocusCapture={() => setPane("board")} onPointerDown={() => setPane("board")}>
          <div className={styles.paneHead}>
            <h2 id="board-title">Whiteboard{partnerHere?.pane === "board" && !partnerHere.away && <span className={styles.tag}>{partnerFirst} is here</span>}</h2>
            <button type="button" className={styles.expand} onClick={() => choose({ layout: layout === "board" ? "split" : "board", pane: "board" })}>
              {layout === "board" ? "Show both" : "Expand whiteboard"}
            </button>
          </div>
          <Whiteboard key={ws.id} board={board} readOnly={readOnly} onChange={setBoard} viewKey={`${ws.id}:${user.id}`} />
          <p className={styles.hint}>Saved together with the notes. Pen, highlighter, shapes, text and sticky notes work with a mouse, pen or finger. Zoom is personal to your view.</p>
        </section>}
      </main>

      <section className={styles.history} aria-labelledby="history-title" data-testid="version-history">
        <div className={styles.historyHead}>
          <h2 id="history-title">Version history</h2>
          <span className={styles.hint}>{history ? `${history.total} saved` : ""}</span>
        </div>
        {historyError ? (
          <p className={styles.hint}>{historyError}</p>
        ) : !history ? (
          <p className={styles.hint} aria-busy="true">Loading saved versions…</p>
        ) : history.items.length === 0 ? (
          <p className={styles.hint}>No saved versions yet.</p>
        ) : (
          <ol className={styles.versionList}>
            {history.items.map(item => (
              <li key={item.version} data-testid="version-row" className={item.is_current ? styles.currentVersion : undefined}>
                <strong>v{item.version}</strong>
                <span>{item.author_id === user.id ? "You" : partner.name}</span>
                <span>{when(item.created_at)}</span>
                <span>{item.notes_length.toLocaleString()} notes characters · {item.whiteboard_elements} objects</span>
                {item.is_current && <em>Current</em>}
              </li>
            ))}
          </ol>
        )}
        <p className={styles.hint}>Every save is kept on the server. Opening an older version in the editor is not supported yet.</p>
      </section>

      <footer className={styles.syncNote}>
        Saved versions, not live co-editing: Mentora checks for {partnerFirst}&rsquo;s saves every {POLL_MS / 1000} seconds. This room has no audio or video and records nothing; use the call app you agreed on.
      </footer>
    </div>
  );
}

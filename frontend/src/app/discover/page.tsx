"use client";

/**
 * UC-02 / UC-06 Discover mentors (S4-04, SCRUM-56).
 * Need-first: the learner writes what they are stuck on; Mentora deals stored mentor
 * profiles one at a time, best fit first (GET /api/mentors, need-first-v2 ranking).
 * There is no hard-coded mentor list. The query lives in the URL so a refresh or a
 * shared link re-runs the same stored-data search.
 */
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import ConnectAction from "@/components/connections/ConnectAction";
import RequestsPile from "@/components/discovery/RequestsPile";
import MentorCard from "@/components/discovery/MentorCard";
import MentorTile from "@/components/discovery/MentorTile";
import g from "@/components/discovery/grid.module.css";
import IntakeChat from "@/components/discovery/IntakeChat";
import NeedCard from "@/components/discovery/NeedCard";
import RecentNeeds, { useRecentNeeds } from "@/components/discovery/RecentNeeds";
import styles from "@/components/discovery/discovery.module.css";
import { grotesk } from "@/lib/fonts";
import {
  EMPTY_QUERY, PAGE_SIZE, bookingHref, hasFilters, queryFromSearch, queryToParams, searchMentors,
  type DiscoveryQuery, type MentorResult,
} from "@/lib/discovery-api";
import { toMentorView } from "@/lib/mentor-preview";
import { connectionWith, requestConnection, type Connection } from "@/lib/connection-api";
import { useConnections } from "@/lib/use-connections";
import { isUnauthenticated, isExpired, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";

type Status = "loading" | "ready" | "error";
type View = "grid" | "deck";
const VIEW_KEY = "mentora:discover-view";
type Direction = "left" | "right";
type Point = { x: number; y: number };
/** Where the thrown card flies to, and how it is tilted on the way. */
type Flight = Point & { rot: number };
const THROW_DISTANCE = 110; // px dragged that always counts as a throw
const FLICK_SPEED = 0.55; // px/ms: a fast flick throws even a short drag
const FLIGHT_MS = 320;

export default function DiscoverPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [query, setQuery] = useState<DiscoveryQuery | null>(null);
  const [seed, setSeed] = useState(""); // the typed need Meowtor follows up on
  const { needs, remember } = useRecentNeeds(user?.id);
  const [items, setItems] = useState<MentorResult[]>([]);
  const [total, setTotal] = useState(0);
  const [index, setIndex] = useState(0);
  const [status, setStatus] = useState<Status>("loading");
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const [announcement, setAnnouncement] = useState("");
  // Hold-and-throw physics: the card follows the pointer, tilts around where it was
  // grabbed, and is thrown left (skip) or right (keep) by distance or flick speed.
  const [drag, setDrag] = useState<(Point & { fromTop: boolean }) | null>(null);
  const [flight, setFlight] = useState<Flight | null>(null);
  const grab = useRef<{ start: Point; fromTop: boolean; samples: { x: number; y: number; t: number }[] } | null>(null);
  const leaving = flight !== null;
  const requestId = useRef(0);
  const deckRef = useRef<HTMLDivElement>(null);
  // "Compare" (grid) is the default: learners asked to see many profiles at once.
  // The one-at-a-time deck stays one click away; the choice is remembered per browser.
  const [view, setViewState] = useState<View>("grid");
  useEffect(() => {
    try { if (localStorage.getItem(VIEW_KEY) === "deck") void Promise.resolve().then(() => setViewState("deck")); } catch { /* storage blocked */ }
  }, []);
  function setView(next: View) {
    setViewState(next);
    try { localStorage.setItem(VIEW_KEY, next); } catch { /* storage blocked */ }
    setAnnouncement(next === "grid" ? `Comparing ${items.length} mentors.` : `One at a time: ${items[index]?.name ?? ""}.`);
  }

  const toLogin = useCallback((error: unknown) => {
    const path = `${location.pathname}${location.search}`;
    router.replace(loginHref(path, isExpired(error) ? "expired" : "signin"));
  }, [router]);

  const run = useCallback(async (next: DiscoveryQuery) => {
    const id = ++requestId.current;
    setStatus("loading"); setError("");
    try {
      const result = await searchMentors(next, 0, PAGE_SIZE);
      if (id !== requestId.current) return;
      setItems(result.items); setTotal(result.total); setIndex(0);
      setStatus("ready");
      setAnnouncement(result.total === 0
        ? "No mentors match this yet."
        : `${result.total} mentor${result.total === 1 ? "" : "s"} found. Showing ${result.items[0].name} first.`);
    } catch (error) {
      if (id !== requestId.current) return;
      if (isUnauthenticated(error)) { toLogin(error); return; }
      setError((error as Error).message); setStatus("error");
    }
  }, [toLogin]);

  useEffect(() => {
    let alive = true;
    (async () => {
      const initial = queryFromSearch(location.search);
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(loginHref(`${location.pathname}${location.search}`, session.expired ? "expired" : "signin"));
          return;
        }
        if (needsOnboarding(session.user)) { router.replace(`/onboarding?next=${encodeURIComponent("/discover" + location.search)}`); return; }
        setUser(session.user); setQuery(initial);
        await run(initial);
      } catch (error) {
        if (!alive) return;
        setQuery(initial); setError((error as Error).message); setStatus("error");
      }
    })();
    return () => { alive = false; };
  }, [router, run]);

  const loadMore = useCallback(async () => {
    if (!query || loadingMore) return;
    setLoadingMore(true);
    try {
      const result = await searchMentors(query, items.length, PAGE_SIZE);
      setItems(previous => [...previous, ...result.items.filter(item => !previous.some(p => p.user_id === item.user_id))]);
      setTotal(result.total);
    } catch (error) {
      if (isUnauthenticated(error)) { toLogin(error); return; }
      setError((error as Error).message);
    } finally { setLoadingMore(false); }
  }, [query, loadingMore, items.length, toLogin]);


  function search(next: DiscoveryQuery) {
    const params = queryToParams(next).toString();
    history.replaceState(null, "", params ? `/discover?${params}` : "/discover");
    setQuery(next);
    void run(next);
  }

  const current = items[index] ?? null;
  const connections = useConnections(user?.id);
  const me = user ? { id: user.id, name: user.name, avatar_url: null } : null;
  const upsert = (next: Connection) => connections.setItems(list => [next, ...list.filter(c => c.id !== next.id && c.mentor.id !== next.mentor.id)]);

  // If the deck was briefly replaced by a loading card, give keyboard focus back to it.
  const deckFocused = useRef(false);
  useEffect(() => {
    if (current && deckFocused.current && document.activeElement === document.body) deckRef.current?.focus({ preventScroll: true });
  }, [current]);
  const canBook = user?.role === "learner";
  const reduceMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function advance(direction: Direction, step = 1, from: Point = { x: 0, y: 0 }, velocity: Point = { x: 0, y: 0 }, fromTop = true) {
    const next = index + step;
    const finish = () => {
      setFlight(null); setDrag(null); setIndex(next);
      // Fetch the next page before the learner reaches the bottom of the deck.
      if (!error && items.length < total && next >= items.length - 3) void loadMore();
      const upcoming = items[next];
      setAnnouncement(upcoming ? `Mentor ${next + 1} of ${total}: ${upcoming.name}.` : "You have seen every mentor for this search.");
      deckRef.current?.focus({ preventScroll: true });
    };
    if (reduceMotion() || step < 0) { finish(); return; }
    const sign = direction === "right" ? 1 : -1;
    const away = window.innerWidth + 200;
    setFlight({
      x: sign * Math.max(away, Math.abs(from.x) + Math.abs(velocity.x) * FLIGHT_MS),
      y: from.y + velocity.y * FLIGHT_MS + 60,
      rot: sign * (fromTop ? 28 : -28),
    });
    window.setTimeout(finish, FLIGHT_MS);
  }

  type Throw = { from?: Point; velocity?: Point; fromTop?: boolean };

  function skip(motion: Throw = {}) { if (current && !leaving) advance("left", 1, motion.from, motion.velocity, motion.fromTop); }

  /** Right swipe: ask this mentor to connect. Booking opens once they accept. */
  function connect(motion: Throw = {}) {
    if (!current || !query || leaving) return;
    const existing = connectionWith(connections.items, current.user_id);
    if (canBook && me && (!existing || existing.status === "declined")) {
      const mentor = { id: current.user_id, name: current.name, avatar_url: current.avatar_url ?? null };
      requestConnection(mentor, query.goal, query.course)
        .then(next => { upsert(next); setAnnouncement(`Request sent to ${current.name}. You can book once they accept.`); })
        .catch(e => setError((e as Error).message));
    }
    advance("right", 1, motion.from, motion.velocity, motion.fromTop);
  }

  function back() { if (index > 0 && !leaving) advance("left", -1); }


  function onDeckKey(event: React.KeyboardEvent) {
    if (event.target !== deckRef.current) return;
    if (event.key === "ArrowLeft") { event.preventDefault(); skip(); }
    if (event.key === "ArrowRight") { event.preventDefault(); connect(); }
  }

  // Hold the card with a finger, pen or mouse and throw it.
  function onPointerDown(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.button !== 0 || leaving) return;
    const rect = event.currentTarget.getBoundingClientRect();
    grab.current = {
      start: { x: event.clientX, y: event.clientY },
      fromTop: event.clientY - rect.top < rect.height / 2,
      samples: [{ x: event.clientX, y: event.clientY, t: event.timeStamp }],
    };
    event.currentTarget.setPointerCapture(event.pointerId);
    setDrag({ x: 0, y: 0, fromTop: grab.current.fromTop });
  }
  function onPointerMove(event: ReactPointerEvent) {
    const held = grab.current;
    if (!held) return;
    held.samples = [...held.samples.slice(-5), { x: event.clientX, y: event.clientY, t: event.timeStamp }];
    setDrag({ x: event.clientX - held.start.x, y: event.clientY - held.start.y, fromTop: held.fromTop });
  }
  function onPointerUp() {
    const held = grab.current;
    grab.current = null;
    if (!held || !drag) return;
    const first = held.samples[0], last = held.samples[held.samples.length - 1];
    const dt = Math.max(last.t - first.t, 1);
    const velocity = { x: (last.x - first.x) / dt, y: (last.y - first.y) / dt };
    const flicked = Math.abs(velocity.x) > FLICK_SPEED && Math.abs(drag.x) > 30 && Math.sign(velocity.x) === Math.sign(drag.x);
    const motion = { from: { x: drag.x, y: drag.y }, velocity, fromTop: held.fromTop };
    if (drag.x <= -THROW_DISTANCE || (flicked && drag.x < 0)) skip(motion);
    else if (drag.x >= THROW_DISTANCE || (flicked && drag.x > 0)) connect(motion);
    else setDrag(null); // springs back to the deck
  }
  function onPointerCancel() { grab.current = null; setDrag(null); }

  const hasNeed = Boolean(query?.goal.trim());
  const filtered = query ? hasFilters(query) : false;
  const remaining = Math.max(total - index - 1, 0);
  const tilt = drag?.fromTop === false ? -1 : 1;
  const dx = flight?.x ?? drag?.x ?? 0;
  // 0 → 1 as the card travels; the next card rises to take its place.
  const progress = Math.min(Math.abs(flight ? 160 : dx) / 160, 1);
  const cardStyle = flight
    ? { transform: `translate(${flight.x}px, ${flight.y}px) rotate(${flight.rot}deg)`, transition: `transform ${FLIGHT_MS}ms cubic-bezier(.3,.7,.4,1), opacity ${FLIGHT_MS}ms ease-in`, opacity: 0 }
    : drag
      ? { transform: `translate(${drag.x}px, ${drag.y}px) rotate(${(drag.x / 18) * tilt}deg)`, transition: "none" }
      : undefined;
  const cardClass = [styles.top, drag && styles.held].filter(Boolean).join(" ");
  const stampOpacity = Math.min(Math.max((Math.abs(dx) - 20) / 90, 0), 1);

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.inner}>
        <h1 className={styles.srOnly}>Find a mentor</h1>
        {query && <NeedCard key={JSON.stringify(query)} initial={query} busy={status === "loading"} onSearch={next => { setSeed(next.goal.trim()); remember(next.goal.trim()); search(next); }} />}
        {query && user?.role === "learner" && <IntakeChat key={seed} seed={seed} onNeed={goal => { remember(seed, goal); search({ ...query, goal }); }} />}
        {query && user?.role === "learner" && <RecentNeeds needs={needs} onPick={goal => search({ ...query, goal })} />}

        <p className={styles.srOnly} role="status" aria-live="polite">{announcement}</p>

        {status === "error" && (
          <div role="alert" className={styles.error}>
            <span>{error || "Mentor search is unavailable."}</span>
            <button onClick={() => query ? void run(query) : location.reload()}>Try again</button>
          </div>
        )}

        {status === "loading" && (
          <div className={styles.table} aria-busy="true" aria-label="Loading mentors">
            <div className={`${styles.skeleton} ${styles.deckSkeleton}`} />
          </div>
        )}

        {status === "ready" && query && (total === 0 ? (
          <div className={styles.state} data-testid="no-results">
            <h2>{filtered ? "No mentor fits this yet" : "No mentors have published a profile yet"}</h2>
            <p>{filtered
              ? "Try fewer or simpler words, or remove the details you added. A new mentor may cover it soon."
              : "Profiles appear here as soon as mentors publish them."}</p>
            {filtered && <button onClick={() => search(EMPTY_QUERY)}>Start over</button>}
          </div>
        ) : (
          <div className={styles.table}>
            <section className={styles.deckArea} aria-label="Suggested mentors">
              <div className={styles.deckTop}>
                <p>
                  {hasNeed
                    ? <><strong>{total} mentor{total === 1 ? "" : "s"}</strong> for what you wrote, best fit first</>
                    : <><strong>{total} mentor{total === 1 ? "" : "s"}</strong>. Write what you need above to put the best fits on top.</>}
                </p>
                <span className={g.switch} role="group" aria-label="How to show mentors">
                  <button type="button" aria-pressed={view === "grid"} onClick={() => setView("grid")}>Compare</button>
                  <button type="button" aria-pressed={view === "deck"} onClick={() => setView("deck")}>One at a time</button>
                </span>
              </div>
              {view === "deck" && current && <p className={styles.hint} data-testid="deck-position">{index + 1} of {total}</p>}

              {view === "grid" ? (
                <>
                  <ul className={g.grid} data-testid="mentor-grid">
                    {items.map((item, i) => (
                      <li key={item.user_id}>
                        <MentorTile mentor={toMentorView(item)} query={query} rank={i + 1} action={canBook && me ? (
                          <ConnectAction
                            mentor={{ id: item.user_id, name: item.name, avatar_url: item.avatar_url ?? null }}
                            connection={connectionWith(connections.items, item.user_id)}
                            message={query.goal}
                            course={query.course}
                            onChange={next => { upsert(next); setAnnouncement(`Request sent to ${item.name}. You can book once they accept.`); }}
                            className={`${styles.button} ${styles.primary}`}
                            bookHref={bookingHref(item, query)}
                          />
                        ) : undefined} />
                      </li>
                    ))}
                  </ul>
                  {items.length < total && (
                    <div className={g.more}>
                      <span>Showing {items.length} of {total}</span>
                      <button type="button" onClick={() => void loadMore()} disabled={loadingMore}>{loadingMore ? "Loading…" : "Show more mentors"}</button>
                    </div>
                  )}
                  {error && <div role="alert" className={styles.error}><span>{error}</span><button onClick={() => { setError(""); void loadMore(); }}>Try again</button></div>}
                </>
              ) : current ? (
                <>
                  <div
                    ref={deckRef}
                    className={styles.deck}
                    tabIndex={0}
                    aria-roledescription="mentor deck"
                    aria-label={`${current.name}, mentor ${index + 1} of ${total}. Left arrow skips, right arrow asks to connect.`}
                    onKeyDown={onDeckKey}
                    onFocus={() => { deckFocused.current = true; }}
                    onBlur={event => { if (event.relatedTarget) deckFocused.current = false; }}
                  >
                    {remaining > 1 && <div className={`${styles.under} ${styles.under2}`} style={{ transform: `translate(${14 - 7 * progress}px, ${14 - 7 * progress}px)` }} aria-hidden="true" />}
                    {remaining > 0 && <div className={`${styles.under} ${styles.under1}`} style={{ transform: `translate(${7 - 7 * progress}px, ${7 - 7 * progress}px)` }} aria-hidden="true" />}
                    <div
                      key={current.user_id}
                      className={cardClass}
                      style={cardStyle}
                      onPointerDown={onPointerDown}
                      onPointerMove={onPointerMove}
                      onPointerUp={onPointerUp}
                      onPointerCancel={onPointerCancel}
                    >
                      {dx < 0 && <span className={`${styles.stamp} ${styles.stampSkip}`} style={{ opacity: stampOpacity }} aria-hidden="true">Skip</span>}
                      {dx > 0 && <span className={`${styles.stamp} ${styles.stampKeep}`} style={{ opacity: stampOpacity }} aria-hidden="true">{canBook ? "Connect" : "Next"}</span>}
                      <MentorCard mentor={toMentorView(current)} query={query} />
                    </div>
                  </div>

                  <div className={styles.deckActions}>
                    <button type="button" onClick={() => skip()} disabled={leaving}>Skip <kbd aria-hidden="true">←</kbd></button>
                    {!canBook || !me ? (
                      <>
                        <button type="button" onClick={() => connect()} disabled={leaving}>Next <kbd aria-hidden="true">→</kbd></button>
                        <p className={styles.hint}>Only learner accounts can ask mentors to connect.</p>
                      </>
                    ) : (
                      <>
                        <button type="button" onClick={() => connect()} disabled={leaving}>{connectionWith(connections.items, current.user_id)?.status === "pending" || connectionWith(connections.items, current.user_id)?.status === "accepted" ? "Next" : "Connect"} <kbd aria-hidden="true">→</kbd></button>
                        <ConnectAction
                          key={current.user_id}
                          mentor={{ id: current.user_id, name: current.name, avatar_url: current.avatar_url ?? null }}
                          connection={connectionWith(connections.items, current.user_id)}
                          message={query.goal}
                          course={query.course}
                          onChange={next => { upsert(next); setAnnouncement(`Request sent to ${current.name}. You can book once they accept.`); }}
                          className={`${styles.button} ${styles.primary}`}
                          bookHref={bookingHref(current, query)}
                        />
                      </>
                    )}
                  </div>
                  {index > 0 && <button type="button" className={styles.backLink} onClick={back}>Back to the previous mentor</button>}
                  {error && <div role="alert" className={styles.error}><span>{error}</span><button onClick={() => { setError(""); void loadMore(); }}>Try again</button></div>}
                </>
              ) : loadingMore ? (
                <div className={`${styles.skeleton} ${styles.deckSkeleton}`} aria-busy="true" aria-label="Loading more mentors" />
              ) : (
                <div className={styles.state} data-testid="deck-end">
                  <h2>You have seen everyone for this</h2>
                  <p>{connections.items.length ? "Your requests are on the right. You can book a mentor once they accept." : "Go through the deck again, or describe what you need in other words."}</p>
                  <button onClick={() => { setIndex(0); setAnnouncement(`Mentor 1 of ${total}: ${items[0]?.name}.`); }}>Go through again</button>
                </div>
              )}
            </section>

            {canBook && <RequestsPile items={connections.items} onRemoved={gone => connections.setItems(list => list.filter(c => c.id !== gone.id))} />}
          </div>
        ))}
      </div>
    </div>
  );
}

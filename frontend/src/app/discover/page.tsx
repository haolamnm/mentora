"use client";

/**
 * UC-02 / UC-06 Discover mentors (S4-04, SCRUM-56).
 * Need-first: the learner writes what they are stuck on; Mentora deals stored mentor
 * profiles one at a time, best fit first (GET /api/mentors, need-first-v2 ranking).
 * There is no hard-coded mentor list. The query lives in the URL so a refresh or a
 * shared link re-runs the same stored-data search.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import KeptPile from "@/components/discovery/KeptPile";
import MentorCard from "@/components/discovery/MentorCard";
import NeedCard from "@/components/discovery/NeedCard";
import styles from "@/components/discovery/discovery.module.css";
import { grotesk } from "@/lib/fonts";
import {
  EMPTY_QUERY, PAGE_SIZE, bookingHref, hasFilters, queryFromSearch, queryToParams, searchMentors,
  type DiscoveryQuery, type MentorResult,
} from "@/lib/discovery-api";
import { readKept, toKept, writeKept, type KeptMentor } from "@/lib/kept-mentors";
import { isUnauthenticated, isExpired, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";

type Status = "loading" | "ready" | "error";
type Leaving = "left" | "right" | null;
const SWIPE_DISTANCE = 110;

export default function DiscoverPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [query, setQuery] = useState<DiscoveryQuery | null>(null);
  const [items, setItems] = useState<MentorResult[]>([]);
  const [total, setTotal] = useState(0);
  const [index, setIndex] = useState(0);
  const [kept, setKept] = useState<KeptMentor[]>([]);
  const [status, setStatus] = useState<Status>("loading");
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const [announcement, setAnnouncement] = useState("");
  const [leaving, setLeaving] = useState<Leaving>(null);
  const [drag, setDrag] = useState(0);
  const dragStart = useRef<number | null>(null);
  const requestId = useRef(0);
  const deckRef = useRef<HTMLDivElement>(null);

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
      setKept(readKept());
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

  // If the deck was briefly replaced by a loading card, give keyboard focus back to it.
  const deckFocused = useRef(false);
  useEffect(() => {
    if (current && deckFocused.current && document.activeElement === document.body) deckRef.current?.focus({ preventScroll: true });
  }, [current]);
  const canBook = user?.role === "learner";
  const reduceMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function advance(direction: Exclude<Leaving, null>, step = 1) {
    const next = index + step;
    const finish = () => {
      setLeaving(null); setDrag(0); setIndex(next);
      // Fetch the next page before the learner reaches the bottom of the deck.
      if (!error && items.length < total && next >= items.length - 3) void loadMore();
      const upcoming = items[next];
      setAnnouncement(upcoming ? `Mentor ${next + 1} of ${total}: ${upcoming.name}.` : "You have seen every mentor for this search.");
      deckRef.current?.focus({ preventScroll: true });
    };
    if (reduceMotion() || step < 0) { finish(); return; }
    setLeaving(direction);
    window.setTimeout(finish, 200);
  }

  function skip() { if (current && !leaving) advance("left"); }

  function keep() {
    if (!current || !query || leaving) return;
    if (!kept.some(item => item.user_id === current.user_id)) {
      const next = [toKept(current, bookingHref(current, query)), ...kept];
      setKept(next); writeKept(next);
    }
    advance("right");
  }

  function back() { if (index > 0 && !leaving) advance("left", -1); }

  function removeKept(id: string) {
    const next = kept.filter(item => item.user_id !== id);
    setKept(next); writeKept(next);
  }

  function onDeckKey(event: React.KeyboardEvent) {
    if (event.target !== deckRef.current) return;
    if (event.key === "ArrowLeft") { event.preventDefault(); skip(); }
    if (event.key === "ArrowRight") { event.preventDefault(); keep(); }
  }

  // Touch/pen/mouse drag on the top card: left skips, right keeps.
  function onPointerDown(event: ReactPointerEvent) {
    if (event.button !== 0 || leaving) return;
    dragStart.current = event.clientX;
    (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId);
  }
  function onPointerMove(event: ReactPointerEvent) {
    if (dragStart.current !== null) setDrag(event.clientX - dragStart.current);
  }
  function onPointerUp() {
    if (dragStart.current === null) return;
    dragStart.current = null;
    if (drag <= -SWIPE_DISTANCE) skip();
    else if (drag >= SWIPE_DISTANCE) keep();
    else setDrag(0);
  }

  const hasNeed = Boolean(query?.goal.trim());
  const filtered = query ? hasFilters(query) : false;
  const remaining = Math.max(total - index - 1, 0);
  const cardStyle = drag && !leaving ? { transform: `translateX(${drag}px) rotate(${drag / 24}deg)`, transition: "none" } : undefined;
  const cardClass = [styles.top, leaving === "left" && styles.leaveLeft, leaving === "right" && styles.leaveRight].filter(Boolean).join(" ");

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.inner}>
        {query && <NeedCard key={JSON.stringify(query)} initial={query} busy={status === "loading"} onSearch={search} />}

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
                {current && <span data-testid="deck-position">{index + 1} of {total}</span>}
              </div>

              {current ? (
                <>
                  <div
                    ref={deckRef}
                    className={styles.deck}
                    tabIndex={0}
                    aria-roledescription="mentor deck"
                    aria-label={`${current.name}, mentor ${index + 1} of ${total}. Left arrow skips, right arrow keeps for later.`}
                    onKeyDown={onDeckKey}
                    onFocus={() => { deckFocused.current = true; }}
                    onBlur={event => { if (event.relatedTarget) deckFocused.current = false; }}
                  >
                    {remaining > 1 && <div className={`${styles.under} ${styles.under2}`} aria-hidden="true" />}
                    {remaining > 0 && <div className={`${styles.under} ${styles.under1}`} aria-hidden="true" />}
                    <div
                      key={current.user_id}
                      className={cardClass}
                      style={cardStyle}
                      onPointerDown={onPointerDown}
                      onPointerMove={onPointerMove}
                      onPointerUp={onPointerUp}
                      onPointerCancel={() => { dragStart.current = null; setDrag(0); }}
                    >
                      {drag <= -40 && <span className={`${styles.stamp} ${styles.stampSkip}`} aria-hidden="true">Skip</span>}
                      {drag >= 40 && <span className={`${styles.stamp} ${styles.stampKeep}`} aria-hidden="true">Keep</span>}
                      <MentorCard mentor={current} hasNeed={hasNeed} />
                    </div>
                  </div>

                  <div className={styles.deckActions}>
                    <button type="button" onClick={skip} disabled={Boolean(leaving)}>Skip <kbd aria-hidden="true">←</kbd></button>
                    <button type="button" onClick={keep} disabled={Boolean(leaving)}>Keep for later <kbd aria-hidden="true">→</kbd></button>
                    {!canBook ? (
                      <p className={styles.hint}>Only learner accounts can book sessions.</p>
                    ) : current.available_slots === 0 ? (
                      <button type="button" className={styles.primary} disabled>No open times right now</button>
                    ) : (
                      <Link className={`${styles.button} ${styles.primary}`} href={bookingHref(current, query)}>
                        Book a time with {current.name}
                      </Link>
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
                  <p>{kept.length ? "Your kept mentors are waiting on the right. Book one, or go through the deck again." : "Go through the deck again, or describe what you need in other words."}</p>
                  <button onClick={() => { setIndex(0); setAnnouncement(`Mentor 1 of ${total}: ${items[0]?.name}.`); }}>Go through again</button>
                </div>
              )}
            </section>

            <KeptPile kept={kept} canBook={canBook} onRemove={removeKept} />
          </div>
        ))}
      </div>
    </div>
  );
}

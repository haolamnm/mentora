"use client";

/**
 * UC-02 / UC-06 Discover mentors (S4-04, SCRUM-56).
 * Data comes only from GET /api/mentors; there is no hard-coded mentor list.
 * Filters live in the URL so a refresh or shared link re-runs the same stored-data query.
 */
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import DiscoveryFilters from "@/components/discovery/DiscoveryFilters";
import MentorProfilePanel from "@/components/discovery/MentorProfilePanel";
import MentorResultCard from "@/components/discovery/MentorResultCard";
import styles from "@/components/discovery/discovery.module.css";
import {
  EMPTY_QUERY, PAGE_SIZE, hasFilters, queryFromSearch, queryToParams, searchMentors,
  type DiscoveryQuery, type MentorResult,
} from "@/lib/discovery-api";
import { isUnauthenticated, isExpired, loadSession, loginHref, needsOnboarding, type SessionUser } from "@/lib/session";

type Status = "loading" | "ready" | "error";

export default function DiscoverPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [query, setQuery] = useState<DiscoveryQuery | null>(null);
  const [items, setItems] = useState<MentorResult[]>([]);
  const [total, setTotal] = useState(0);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [status, setStatus] = useState<Status>("loading");
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const [announcement, setAnnouncement] = useState("");
  const requestId = useRef(0);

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
      setItems(result.items); setTotal(result.total);
      setSelectedId(result.items[0]?.user_id ?? null);
      setStatus("ready");
      setAnnouncement(result.total === 0 ? "No mentors match these filters." : `${result.total} mentor${result.total === 1 ? "" : "s"} found.`);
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

  function search(next: DiscoveryQuery) {
    const params = queryToParams(next).toString();
    history.replaceState(null, "", params ? `/discover?${params}` : "/discover");
    setQuery(next);
    void run(next);
  }

  async function loadMore() {
    if (!query) return;
    setLoadingMore(true); setError("");
    try {
      const result = await searchMentors(query, items.length, PAGE_SIZE);
      setItems(previous => [...previous, ...result.items.filter(item => !previous.some(p => p.user_id === item.user_id))]);
      setTotal(result.total);
      setAnnouncement(`Showing ${Math.min(items.length + result.items.length, result.total)} of ${result.total} mentors.`);
    } catch (error) {
      if (isUnauthenticated(error)) { toLogin(error); return; }
      setError((error as Error).message);
    } finally { setLoadingMore(false); }
  }

  function select(mentor: MentorResult) {
    setSelectedId(mentor.user_id);
    // Stacked layout: the profile sits below the list, so bring it into view after a user selection.
    if (window.matchMedia("(max-width: 980px)").matches) {
      const smooth = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      requestAnimationFrame(() => document.querySelector('[data-testid="mentor-profile"]')?.scrollIntoView({ behavior: smooth ? "smooth" : "auto", block: "start" }));
    }
  }

  const selected = items.find(item => item.user_id === selectedId) ?? null;
  const filtered = query ? hasFilters(query) : false;

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div>
          <p className={styles.eyebrow}>Mentora / Discover</p>
          <h1>Find a mentor <em>for your course.</em></h1>
          <p>Search published mentor profiles by course, subject, level and learning goal. Rankings use stored profile data and open availability.</p>
        </div>
      </header>

      {query && <DiscoveryFilters key={JSON.stringify(query)} initial={query} busy={status === "loading"} onSearch={search} onClear={() => search(EMPTY_QUERY)} />}

      <p className={styles.srOnly} role="status" aria-live="polite">{announcement}</p>

      {status === "error" && (
        <div role="alert" className={styles.error} style={{ marginTop: 20 }}>
          <span>{error || "Mentor search is unavailable."}</span>
          <button onClick={() => query ? void run(query) : location.reload()}>Try again</button>
        </div>
      )}

      {status === "loading" && (
        <div className={styles.layout} style={{ marginTop: 20 }} aria-busy="true" aria-label="Loading mentors">
          <div className={styles.results}>{[0, 1, 2].map(i => <div key={i} className={styles.skeleton} />)}</div>
          <div className={styles.skeleton} style={{ height: 320 }} />
        </div>
      )}

      {status === "ready" && query && (items.length === 0 ? (
        <div className={styles.state} style={{ marginTop: 24 }} data-testid="no-results">
          <h2>No mentors match yet</h2>
          <p>{filtered
            ? "No published profile matches these filters. Try a broader course code, remove the level, or clear the filters."
            : "No mentor has published a profile yet. Check back soon."}</p>
          {filtered && <button onClick={() => search(EMPTY_QUERY)}>Clear filters</button>}
        </div>
      ) : (
        <>
          <div className={styles.summary}>
            <span>{total} mentor{total === 1 ? "" : "s"} · ranked by profile relevance, not a success probability</span>
            <span>Showing {items.length} of {total}</span>
          </div>
          <div className={styles.layout}>
            <div>
              <ul className={styles.results} aria-label="Mentor results">
                {items.map(mentor => <MentorResultCard key={mentor.user_id} mentor={mentor} selected={mentor.user_id === selectedId} onSelect={select} />)}
              </ul>
              {error && <div role="alert" className={styles.error} style={{ marginTop: 14 }}><span>{error}</span><button onClick={() => void loadMore()}>Try again</button></div>}
              {items.length < total && !error && (
                <div className={styles.more}>
                  <button onClick={() => void loadMore()} disabled={loadingMore}>{loadingMore ? "Loading…" : "Show more mentors"}</button>
                </div>
              )}
            </div>
            <MentorProfilePanel mentor={selected} query={query} canBook={user?.role === "learner"} />
          </div>
        </>
      ))}
    </div>
  );
}

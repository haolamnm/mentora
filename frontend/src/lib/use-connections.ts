"use client";

import { useCallback, useEffect, useState } from "react";
import { CONNECTIONS_EVENT, listConnections, getUnreadCount, type Connection } from "./connection-api";

/** How often a new request, or a mentor's answer, is picked up without a page refresh. */
const REFRESH_MS = 15_000;

/** The signed-in person's connections from /api/connections, refreshed on local mutations and every few seconds. */
export function useConnections(meId: string | null | undefined) {
  const [items, setItems] = useState<Connection[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState("");

  const reload = useCallback(async () => {
    if (!meId) return;
    try {
      setItems(await listConnections()); setError("");
    } catch (e) { setError((e as Error).message); }
    finally { setLoaded(true); }
  }, [meId]);

  useEffect(() => {
    // Async load; state is set after the request resolves, not synchronously in the effect.
    const first = setTimeout(() => void reload(), 0);
    const onChange = () => void reload();
    window.addEventListener(CONNECTIONS_EVENT, onChange);
    // A failed background refresh keeps the last list; only a real load shows an error.
    const poll = setInterval(() => {
      if (meId && document.visibilityState === "visible") listConnections().then(setItems).catch(() => undefined);
    }, REFRESH_MS);
    return () => { clearTimeout(first); clearInterval(poll); window.removeEventListener(CONNECTIONS_EVENT, onChange); };
  }, [reload, meId]);

  return { items, setItems, loaded, error, reload };
}

/**
 * Polls GET /connections/unread every 10 seconds.
 * Returns 0 for non-mentors (the server enforces this).
 * Clears to 0 when the mentor opens the Network page (the list endpoint stamps rows as viewed).
 */
export function useUnreadCount(isMentor: boolean) {
  const [count, setCount] = useState(0);

  const refresh = useCallback(async () => {
    if (!isMentor) { setCount(0); return; }
    try {
      setCount(await getUnreadCount());
    } catch {
      // silent — a stale badge is better than a crash
    }
  }, [isMentor]);

  useEffect(() => {
    void refresh();
    const interval = setInterval(() => void refresh(), 10_000);
    // Also refresh immediately when any connection mutation fires locally.
    window.addEventListener(CONNECTIONS_EVENT, refresh);
    return () => {
      clearInterval(interval);
      window.removeEventListener(CONNECTIONS_EVENT, refresh);
    };
  }, [refresh]);

  return count;
}

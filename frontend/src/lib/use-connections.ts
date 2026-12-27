"use client";

import { useCallback, useEffect, useState } from "react";
import { CONNECTIONS_EVENT, listConnections, type Connection } from "./connection-api";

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

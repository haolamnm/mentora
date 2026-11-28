"use client";

import { useCallback, useEffect, useState } from "react";
import { CONNECTIONS_EVENT, listConnections, type Connection } from "./connection-api";

/** The signed-in person's connections from /api/connections, refreshed on local mutations. */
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
    return () => { clearTimeout(first); window.removeEventListener(CONNECTIONS_EVENT, onChange); };
  }, [reload]);

  return { items, setItems, loaded, error, reload };
}

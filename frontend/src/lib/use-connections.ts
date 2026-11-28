"use client";

import { useCallback, useEffect, useState } from "react";
import { CONNECTIONS_EVENT, listConnections, type Connection } from "./connection-api";
import { SESSION_EVENT } from "./session";

/** The signed-in person's connections from the server, re-read after any mutation. */
export function useConnections() {
  const [items, setItems] = useState<Connection[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState("");

  const reload = useCallback(async () => {
    try {
      setItems(await listConnections());
      setError("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoaded(true);
    }
  }, []);

  useEffect(() => {
    const first = setTimeout(() => void reload(), 0);
    const onChange = () => void reload();
    window.addEventListener(CONNECTIONS_EVENT, onChange);
    window.addEventListener(SESSION_EVENT, onChange);
    return () => {
      clearTimeout(first);
      window.removeEventListener(CONNECTIONS_EVENT, onChange);
      window.removeEventListener(SESSION_EVENT, onChange);
    };
  }, [reload]);

  return { items, setItems, loaded, error, reload };
}

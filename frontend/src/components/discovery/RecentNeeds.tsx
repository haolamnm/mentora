"use client";

/** The last few needs this learner searched: their words and Meowtor's version. Kept in this browser only. */
import { useCallback, useEffect, useState } from "react";
import styles from "./intake-chat.module.css";

export type Need = { raw: string; refined?: string };

export function useRecentNeeds(userId?: string) {
  const [needs, setNeeds] = useState<Need[]>([]);
  const key = userId ? `mentora:needs:${userId}` : "";

  useEffect(() => {
    if (!key) return;
    void Promise.resolve().then(() => {
      try { setNeeds(JSON.parse(localStorage.getItem(key) ?? "[]")); } catch { setNeeds([]); }
    });
  }, [key]);

  const remember = useCallback((raw: string, refined?: string) => {
    if (!key || !raw) return;
    setNeeds(list => {
      const next = [{ raw, refined }, ...list.filter(n => n.raw !== raw)].slice(0, 5);
      try { localStorage.setItem(key, JSON.stringify(next)); } catch { /* storage blocked */ }
      return next;
    });
  }, [key]);

  return { needs, remember };
}

export default function RecentNeeds({ needs, onPick }: { needs: Need[]; onPick: (goal: string) => void }) {
  if (!needs.length) return null;
  return (
    <details className={styles.chat}>
      <summary>Recent needs ({needs.length})</summary>
      <ul>
        {needs.map(need => (
          <li key={need.raw}>
            <div>You wrote: {need.raw}</div>
            {need.refined && <div>Meowtor: {need.refined}</div>}
            <button type="button" onClick={() => onPick(need.refined ?? need.raw)}>Search again</button>
          </li>
        ))}
      </ul>
    </details>
  );
}

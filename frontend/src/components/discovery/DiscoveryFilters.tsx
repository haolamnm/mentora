"use client";

import { FormEvent, useState } from "react";
import type { DiscoveryQuery } from "@/lib/discovery-api";
import styles from "./discovery.module.css";

type Props = { initial: DiscoveryQuery; busy: boolean; onSearch: (query: DiscoveryQuery) => void; onClear: () => void };

/** Course / subject / level / goal filters. Values mirror the API limits. */
export default function DiscoveryFilters({ initial, busy, onSearch, onClear }: Props) {
  const [query, setQuery] = useState<DiscoveryQuery>(initial);
  const set = (key: keyof DiscoveryQuery) => (value: string) => setQuery(previous => ({ ...previous, [key]: value }));
  function submit(event: FormEvent) {
    event.preventDefault();
    onSearch(query);
  }
  return (
    <form className={styles.filters} onSubmit={submit} role="search" aria-label="Find a mentor">
      <label>Course<input name="course" value={query.course} maxLength={100} placeholder="e.g. CS162" onChange={e => set("course")(e.target.value)} /></label>
      <label>Subject<input name="subject" value={query.subject} maxLength={100} placeholder="e.g. computer science" onChange={e => set("subject")(e.target.value)} /></label>
      <label>Level
        <select name="level" value={query.level} onChange={e => set("level")(e.target.value)}>
          <option value="">Any level</option>
          <option value="high_school">High school</option>
          <option value="university">University</option>
        </select>
      </label>
      <label>Learning goal<input name="goal" value={query.goal} maxLength={500} placeholder="e.g. AVL tree rotations" onChange={e => set("goal")(e.target.value)} /></label>
      <div className={styles.actions}>
        <button type="submit" className={styles.primary} disabled={busy}>{busy ? "Searching…" : "Find mentors"}</button>
        <button type="button" disabled={busy} onClick={() => { setQuery({ course: "", subject: "", level: "", goal: "" }); onClear(); }}>Clear</button>
      </div>
    </form>
  );
}

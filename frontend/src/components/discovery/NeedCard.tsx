"use client";

import { FormEvent, useState } from "react";
import { EMPTY_QUERY, EXAMPLE_NEEDS, type DiscoveryQuery } from "@/lib/discovery-api";
import styles from "./discovery.module.css";

type Props = { initial: DiscoveryQuery; busy: boolean; onSearch: (query: DiscoveryQuery) => void };

/**
 * The learner writes their need on a ruled flashcard, in their own words.
 * Subject, course and level are optional refinements kept behind "Add details".
 */
export default function NeedCard({ initial, busy, onSearch }: Props) {
  const [query, setQuery] = useState<DiscoveryQuery>(initial);
  const set = (key: keyof DiscoveryQuery) => (value: string) => setQuery(previous => ({ ...previous, [key]: value }));
  const detailed = Boolean(initial.course || initial.subject || initial.level);

  function submit(event: FormEvent) {
    event.preventDefault();
    onSearch(query);
  }

  return (
    <form className={styles.need} onSubmit={submit} role="search" aria-label="Find a mentor">
      <label className={styles.needQuestion} htmlFor="need">What are you stuck on?</label>
      <textarea
        id="need"
        name="goal"
        rows={2}
        maxLength={500}
        value={query.goal}
        placeholder="Write it the way you would tell a friend, e.g. I keep mixing up AVL rotations and my exam is on Friday"
        onChange={event => set("goal")(event.target.value)}
        onKeyDown={event => {
          if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); onSearch(query); }
        }}
      />
      <div className={styles.examples} aria-label="Examples">
        {EXAMPLE_NEEDS.map(example => (
          <button key={example} type="button" className={styles.chip} onClick={() => set("goal")(example)}>{example}</button>
        ))}
      </div>

      <details className={styles.details} open={detailed}>
        <summary>Add details (optional)</summary>
        <div className={styles.detailFields}>
          <label><span>Subject</span><input name="subject" value={query.subject} maxLength={100} placeholder="Mathematics" onChange={e => set("subject")(e.target.value)} /></label>
          <label><span>Course code</span><input name="course" value={query.course} maxLength={100} placeholder="CS162" onChange={e => set("course")(e.target.value)} /></label>
          <label><span>Level</span>
            <select name="level" value={query.level} onChange={e => set("level")(e.target.value)}>
              <option value="">Any level</option>
              <option value="high_school">High school</option>
              <option value="university">University</option>
            </select>
          </label>
        </div>
      </details>

      <div className={styles.needActions}>
        <button type="submit" className={styles.primary} disabled={busy}>{busy ? "Finding mentors…" : "Show my mentors"}</button>
        <button type="button" className={styles.ghost} disabled={busy} onClick={() => { setQuery(EMPTY_QUERY); onSearch(EMPTY_QUERY); }}>Start over</button>
      </div>
    </form>
  );
}

/**
 * Turns the server's explainable ranking into plain sentences for one learner:
 * why this mentor fits what *they* wrote. Every reason comes from returned data
 * (matched words, course, level, open times, track record). The track record may be
 * sample data until S4-28/S4-35 land; the card labels it.
 */
import { levelText, type DiscoveryQuery } from "./discovery-api";
import type { MentorView } from "./mentor-preview";

/** Lenient word folding for display: lower case, no accents, light plural folding. */
export function fold(word: string): string {
  const plain = word.toLowerCase().replace(/đ/g, "d").normalize("NFD").replace(/\p{Mn}/gu, "");
  return plain.length > 3 && plain.endsWith("s") && !plain.endsWith("ss") ? plain.slice(0, -1) : plain;
}

/** Shows matched terms in the learner's own spelling ("cây", not "cay"). */
export function wordsFromNeed(terms: string[], need: string): string[] {
  const own = new Map<string, string>();
  for (const word of need.match(/[\p{L}\p{N}_]+/gu) ?? []) {
    const key = fold(word);
    if (!own.has(key)) own.set(key, word);
  }
  return terms.map(term => own.get(fold(term)) ?? term);
}

export type FitReason = { text: string; points?: string; good: boolean };
export type Fit = { verdict: string; tone: "strong" | "good" | "partial" | "none"; reasons: FitReason[] };

const list = (items: string[]) =>
  items.length <= 1 ? items.join("") : `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`;

export function explainFit(mentor: MentorView, query: DiscoveryQuery): Fit {
  const { signals, max_points: max, matched_terms: terms, score } = mentor.match;
  const need = query.goal.trim();
  const record = mentor.track_record;
  const reasons: FitReason[] = [];

  if (need) {
    const words = wordsFromNeed(terms, need).map(word => `“${word}”`);
    reasons.push(terms.length
      ? { text: `Their profile covers ${list(words)}, which you asked about`, points: `${signals.goal_points}/${max.goal}`, good: true }
      : { text: "Nothing in their profile mentions what you wrote yet", points: `0/${max.goal}`, good: false });
  }
  const course = query.course.trim().toUpperCase();
  if (course) {
    reasons.push(signals.course_points
      ? { text: `Teaches ${course}, the course you added`, points: `${signals.course_points}/${max.course}`, good: true }
      : { text: `Does not list ${course}`, points: `0/${max.course}`, good: false });
  }
  if (query.level && mentor.school_level === query.level) {
    reasons.push({ text: `Mentors at ${levelText(query.level).toLowerCase()} level, like you asked`, good: true });
  }
  reasons.push(mentor.available_slots
    ? { text: `Free for ${mentor.available_slots} upcoming hour${mentor.available_slots === 1 ? "" : "s"}, so you can book soon`, points: `${signals.availability_points}/${max.availability}`, good: true }
    : { text: "No open times right now", points: `0/${max.availability}`, good: false });
  if (record.sessions_completed > 0) {
    const back = record.returning_learners ? `, and ${record.returning_learners} came back for more` : "";
    const sample = mentor.sample.record ? " (sample data)" : "";
    reasons.push({ text: `Has already helped ${record.learners_helped} learner${record.learners_helped === 1 ? "" : "s"} on Mentora${back}${sample}`, good: true });
  }

  const firstName = mentor.name.replace(/\s*\(.*\)$/, "").split(" ").slice(-1)[0] || mentor.name;
  if (!need && !course) return { verdict: `Tell us what you need to see how ${firstName} fits you`, tone: "none", reasons };
  if (score >= 70) return { verdict: `Strong fit for what you need`, tone: "strong", reasons };
  if (score >= 40) return { verdict: `Good fit for what you need`, tone: "good", reasons };
  if (score > 10) return { verdict: `Partly fits what you need`, tone: "partial", reasons };
  return { verdict: `Not much in common with what you wrote`, tone: "none", reasons };
}

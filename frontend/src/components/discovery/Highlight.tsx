import { Fragment } from "react";
import styles from "./discovery.module.css";

/** Marks whole-word matches of the ranking's matched terms, so the reason for a match is visible in the text itself. */
export default function Highlight({ text, terms }: { text: string; terms: string[] }) {
  const words = terms.filter(Boolean).map(term => term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  if (!words.length) return <>{text}</>;
  const pattern = new RegExp(`(?<![\\p{L}\\p{N}_])(${words.join("|")})(?![\\p{L}\\p{N}_])`, "giu");
  const parts = text.split(pattern);
  return <>{parts.map((part, i) => i % 2 ? <mark key={i} className={styles.mark}>{part}</mark> : <Fragment key={i}>{part}</Fragment>)}</>;
}

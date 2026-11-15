import { Fragment } from "react";
import { fold } from "@/lib/fit-reasons";
import styles from "./discovery.module.css";

/** Marks the words the ranking matched, so the reason for a suggestion is visible in the mentor's own text. */
export default function Highlight({ text, terms }: { text: string; terms: string[] }) {
  const wanted = new Set(terms.filter(Boolean).map(fold));
  if (!wanted.size) return <>{text}</>;
  const parts = text.split(/([\p{L}\p{N}_]+)/u);
  return <>{parts.map((part, i) => i % 2 && wanted.has(fold(part)) ? <mark key={i} className={styles.mark}>{part}</mark> : <Fragment key={i}>{part}</Fragment>)}</>;
}

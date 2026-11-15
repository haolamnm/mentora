import { Fragment } from "react";
import styles from "./discovery.module.css";

/** Same folding as the server's need-first ranking: lower case, no accents, light plural folding. */
function fold(word: string): string {
  const plain = word.toLowerCase().replace(/đ/g, "d").normalize("NFD").replace(/\p{Mn}/gu, "");
  return plain.length > 3 && plain.endsWith("s") && !plain.endsWith("ss") ? plain.slice(0, -1) : plain;
}

/** Marks the words the ranking matched, so the reason for a suggestion is visible in the mentor's own text. */
export default function Highlight({ text, terms }: { text: string; terms: string[] }) {
  const wanted = new Set(terms.filter(Boolean));
  if (!wanted.size) return <>{text}</>;
  const parts = text.split(/([\p{L}\p{N}_]+)/u);
  return <>{parts.map((part, i) => i % 2 && wanted.has(fold(part)) ? <mark key={i} className={styles.mark}>{part}</mark> : <Fragment key={i}>{part}</Fragment>)}</>;
}

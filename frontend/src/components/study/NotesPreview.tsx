import { Fragment, type ReactNode } from "react";
import styles from "./study.module.css";

/**
 * Read view of the shared notes. A small, safe subset of Markdown built as React
 * elements (never innerHTML): headings, lists, quotes, ``` code blocks, `code`, **bold**,
 * and $…$ / $$…$$ maths shown as LaTeX source. The saved text itself is unchanged.
 */
function inline(text: string, key: string): ReactNode[] {
  const parts = text.split(/(`[^`]+`|\*\*[^*]+\*\*|\$[^$\n]+\$)/g);
  return parts.filter(Boolean).map((part, i) => {
    const k = `${key}-${i}`;
    if (part.startsWith("`") && part.endsWith("`") && part.length > 1) return <code key={k}>{part.slice(1, -1)}</code>;
    if (part.startsWith("**") && part.endsWith("**") && part.length > 3) return <strong key={k}>{part.slice(2, -2)}</strong>;
    if (part.startsWith("$") && part.endsWith("$") && part.length > 2) return <span key={k} className={styles.math} title="LaTeX">{part.slice(1, -1)}</span>;
    return <Fragment key={k}>{part}</Fragment>;
  });
}

export default function NotesPreview({ text }: { text: string }) {
  if (!text.trim()) return <p className={styles.previewEmpty}>Nothing written yet.</p>;
  const lines = text.split("\n");
  const out: ReactNode[] = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    const fence = line.match(/^```\s*(\S*)/);
    if (fence || line.trim() === "$$") {
      const close = fence ? "```" : "$$";
      const body: string[] = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith(close)) body.push(lines[i++]);
      i++;
      out.push(fence
        ? <pre key={i} className={styles.code} data-lang={fence[1] || undefined}><code>{body.join("\n")}</code></pre>
        : <pre key={i} className={`${styles.code} ${styles.mathBlock}`} title="LaTeX">{body.join("\n")}</pre>);
      continue;
    }
    const heading = line.match(/^(#{1,3})\s+(.*)/);
    if (heading) {
      const Tag = (["h3", "h4", "h5"] as const)[heading[1].length - 1];
      out.push(<Tag key={i}>{inline(heading[2], `h${i}`)}</Tag>);
      i++; continue;
    }
    if (/^\s*([-*]|\d+\.)\s+/.test(line)) {
      const ordered = /^\s*\d+\./.test(line);
      const items: ReactNode[] = [];
      while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) {
        items.push(<li key={i}>{inline(lines[i].replace(/^\s*([-*]|\d+\.)\s+/, ""), `l${i}`)}</li>);
        i++;
      }
      out.push(ordered ? <ol key={`o${i}`}>{items}</ol> : <ul key={`u${i}`}>{items}</ul>);
      continue;
    }
    if (line.startsWith(">")) { out.push(<blockquote key={i}>{inline(line.replace(/^>\s?/, ""), `q${i}`)}</blockquote>); i++; continue; }
    if (line.trim()) out.push(<p key={i}>{inline(line, `p${i}`)}</p>);
    i++;
  }
  return <div className={styles.preview}>{out}</div>;
}

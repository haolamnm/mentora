import styles from "./discovery.module.css";

// Muted inks from the study-desk palette; picked by user id so a mentor keeps the same colour.
const INKS = ["#2346D5", "#1E6B45", "#8A3FB8", "#B4521F", "#0F6E85", "#A12E5B"];

function initials(name: string): string {
  const words = name.replace(/\(.*?\)/g, "").trim().split(/\s+/).filter(Boolean);
  return ((words[0]?.[0] ?? "") + (words.length > 1 ? words[words.length - 1][0] : "")).toUpperCase() || "?";
}

function ink(id: string): string {
  let hash = 0;
  for (const ch of id) hash = (hash * 31 + ch.charCodeAt(0)) >>> 0;
  return INKS[hash % INKS.length];
}

/**
 * The mentor's photo (from their Google account, once S4-05 provides it) or their initials.
 * No stock or generated faces: a learner should never see a face that is not the mentor's.
 */
export default function Avatar({ id, name, url, size = 72 }: { id: string; name: string; url: string | null; size?: number }) {
  if (url) {
    // eslint-disable-next-line @next/next/no-img-element -- remote https profile photo, size is fixed by CSS
    return <img className={styles.avatar} src={url} alt={`Photo of ${name}`} width={size} height={size} referrerPolicy="no-referrer" />;
  }
  return (
    <span className={styles.avatar} style={{ width: size, height: size, background: ink(id), fontSize: size * 0.38 }} role="img" aria-label={`${name}, no photo yet`}>
      {initials(name)}
    </span>
  );
}

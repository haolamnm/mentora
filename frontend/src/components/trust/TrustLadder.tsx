/**
 * Four-rung trust ladder for a mentor profile. Public view shows where the mentor stands;
 * the mentor's own view (`own`) also says what to do next and links to the evidence page.
 */
import Link from "next/link";
import { checkState, nextStep, trustLevel, TRUST_LEVELS, type TrustInput } from "@/lib/trust";
import styles from "./trust.module.css";

export function TrustBadge(input: TrustInput) {
  const level = trustLevel(input);
  const pending = level === 0 && checkState(input.credential_status) === "pending";
  return (
    <span className={styles.badge} data-level={level} data-testid="trust-badge">
      <span aria-hidden="true" className={styles.pips}>{[0, 1, 2, 3].map(i => <i key={i} className={i <= level ? styles.on : undefined} />)}</span>
      {pending ? "Grades being checked" : TRUST_LEVELS[level].label}
    </span>
  );
}

export default function TrustLadder({ own = false, ...input }: TrustInput & { own?: boolean }) {
  const level = trustLevel(input);
  const state = checkState(input.credential_status);
  return (
    <section className={styles.ladder} aria-labelledby="trust-title" data-testid="trust-ladder" data-level={level}>
      <h2 id="trust-title">{own ? "Your trust level" : "Trust level"}</h2>
      <ol>
        {TRUST_LEVELS.map((rung, i) => {
          const current = i === level;
          const note = i === 1 && state === "pending" ? "Being checked" : i === 1 && state === "rejected" ? "Not accepted" : null;
          return (
            <li key={rung.key} className={`${i <= level ? styles.done : ""} ${current ? styles.current : ""}`} aria-current={current ? "step" : undefined}>
              <strong>{rung.label}</strong>
              <span>{note ?? rung.rule}</span>
            </li>
          );
        })}
      </ol>
      {own && (
        <p className={styles.next} data-testid="trust-next">
          {nextStep(input)}{" "}
          {level === 0 && state !== "pending" && <Link href="/credentials">Send evidence</Link>}
        </p>
      )}
      {!own && (
        <p className={styles.note}>
          {input.review_count ? `${input.review_count} review${input.review_count === 1 ? "" : "s"}, average ${(input.overall ?? 0).toFixed(1)} of 5.` : "No reviews yet."}
          {" "}Mentora checks grade evidence, not teaching skill.
        </p>
      )}
    </section>
  );
}

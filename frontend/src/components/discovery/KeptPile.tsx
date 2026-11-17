import Link from "next/link";
import type { KeptMentor } from "@/lib/kept-mentors";
import styles from "./discovery.module.css";

type Props = { kept: KeptMentor[]; canBook: boolean; onRemove: (id: string) => void };

/** Mentors the learner set aside. Stored only in this browser, and labelled as such. */
export default function KeptPile({ kept, canBook, onRemove }: Props) {
  return (
    <aside className={styles.pile} aria-labelledby="kept-heading" data-testid="kept-pile">
      <h2 id="kept-heading">Kept for later <span>{kept.length}</span></h2>
      {kept.length === 0 ? (
        <p className={styles.pileEmpty}>Press Keep on a mentor you like and they wait here while you look at the rest.</p>
      ) : (
        <ul>
          {kept.map(mentor => (
            <li key={mentor.user_id}>
              <div>
                <strong>{mentor.name}</strong>
                <small>{mentor.available_slots ? `${mentor.available_slots} open time${mentor.available_slots === 1 ? "" : "s"}` : "No open times"}</small>
              </div>
              <div className={styles.pileActions}>
                {canBook && mentor.available_slots > 0 && <Link href={mentor.booking_href}>Book</Link>}
                <button type="button" onClick={() => onRemove(mentor.user_id)} aria-label={`Remove ${mentor.name}`}>Remove</button>
              </div>
            </li>
          ))}
        </ul>
      )}
      <p className={styles.pileNote}>Saved on this device only.</p>
    </aside>
  );
}

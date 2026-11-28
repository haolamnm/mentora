import Link from "next/link";
import { useState } from "react";
import { STATUS_TEXT, bookingHrefFor, removeConnection, type Connection } from "@/lib/connection-api";
import styles from "./discovery.module.css";

type Props = { items: Connection[]; sample?: boolean; onRemoved: (connection: Connection) => void };

/** Mentors the learner asked to connect with. Booking opens only after the mentor accepts. */
export default function RequestsPile({ items, sample, onRemoved }: Props) {
  const [error, setError] = useState("");
  async function remove(connection: Connection) {
    setError("");
    try {
      await removeConnection(connection);
      onRemoved(connection);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <aside className={styles.pile} aria-labelledby="requests-heading" data-testid="requests-pile">
      <h2 id="requests-heading">Your requests <span>{items.length}</span></h2>
      {error && <p role="alert" className={styles.pileEmpty}>{error}</p>}
      {items.length === 0 ? (
        <p className={styles.pileEmpty}>Swipe right or press Ask to connect. The mentor sees what you need, and once they accept you can book their open times.</p>
      ) : (
        <ul>
          {items.map(c => (
            <li key={c.id} data-state={c.status}>
              <div>
                <strong>{c.mentor.name}</strong>
                <small className={styles[`req_${c.status}`]}>{STATUS_TEXT[c.status]}</small>
              </div>
              <div className={styles.pileActions}>
                {c.status === "accepted" && <Link href={bookingHrefFor(c)}>Book</Link>}
                {c.status !== "declined" && (
                  <button type="button" onClick={() => void remove(c)} aria-label={`${c.status === "pending" ? "Withdraw request to" : "Remove"} ${c.mentor.name}`}>
                    {c.status === "pending" ? "Withdraw" : "Remove"}
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}
      <p className={styles.pileNote}>
        <Link href="/connections">See all requests</Link>
        {sample && <> · <span className={styles.sample} title="The connections service is not on the server yet">Sample</span> saved on this device only</>}
      </p>
    </aside>
  );
}

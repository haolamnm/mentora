"use client";

import Link from "next/link";
import { useState } from "react";
import { bookingHrefFor, requestConnection, type Connection, type Person } from "@/lib/connection-api";

type Props = {
  me: Person;
  mentor: Person;
  connection: Connection | undefined;
  sample: boolean;
  /** The learner's need in their own words; sent with the request. */
  message: string;
  course: string;
  onChange: (connection: Connection) => void;
  className?: string;
  /** Booking link to use once connected (keeps discovery context); defaults to the connection's. */
  bookHref?: string;
};

/**
 * One place that decides what a learner can do with a mentor:
 * ask to connect → wait for the mentor → book once accepted.
 */
export default function ConnectAction({ me, mentor, connection, sample, message, course, onChange, className, bookHref }: Props) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const first = mentor.name.replace(/\s*\(.*\)$/, "").split(" ")[0];

  async function ask() {
    setBusy(true); setError("");
    try { onChange(await requestConnection(me, mentor, message, course, sample)); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }

  if (connection?.status === "accepted") {
    return <Link className={className} href={bookHref ?? bookingHrefFor(connection)} data-testid="connect-action" data-state="accepted">Book a time with {mentor.name}</Link>;
  }
  if (connection?.status === "pending") {
    return <button type="button" className={className} disabled data-testid="connect-action" data-state="pending">Request sent · waiting for {first}</button>;
  }
  return (
    <>
      <button type="button" className={className} disabled={busy} onClick={() => void ask()} data-testid="connect-action" data-state={connection?.status ?? "none"}>
        {connection?.status === "declined" ? `Ask ${first} again` : `Ask to connect with ${first}`}
      </button>
      {error && <span role="alert">{error}</span>}
    </>
  );
}

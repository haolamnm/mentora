/**
 * Real mentor connections (specs/008-mentor-connections).
 * The server owns every request; there is no browser-storage fallback.
 */
import { api } from "./api";

export type ConnectionStatus = "pending" | "accepted" | "declined";
export type Person = { id: string; name: string; avatar_url: string | null };
export type Connection = {
  id: string;
  learner: Person;
  mentor: Person;
  status: ConnectionStatus;
  /** What the learner needs, in their own words (from the discovery need card). */
  message: string;
  course: string;
  created_at: string;
  responded_at: string | null;
};

/** Fired in this tab whenever a connection changes, so the navbar badge and feed stay in step. */
export const CONNECTIONS_EVENT = "mentora:connections-changed";
const changed = () => { try { window.dispatchEvent(new Event(CONNECTIONS_EVENT)); } catch { /* not in a browser */ } };

/** Requests the signed-in person sent (learner) or received (mentor), newest first. */
export async function listConnections(): Promise<Connection[]> {
  return api<Connection[]>("/connections");
}

export async function requestConnection(mentorId: string, message: string, course: string): Promise<Connection> {
  const made = await api<Connection>("/connections", "POST", {
    mentor_id: mentorId,
    message: message.trim().slice(0, 500),
    course: course.trim().slice(0, 100),
  });
  changed();
  return made;
}

export async function respondToConnection(connection: Connection, accept: boolean): Promise<Connection> {
  const action = accept ? "accept" : "decline";
  const next = await api<Connection>(`/connections/${encodeURIComponent(connection.id)}/${action}`, "POST");
  changed();
  return next;
}

/** Learner withdraws a pending request, or either side ends an accepted connection. */
export async function removeConnection(connection: Connection): Promise<void> {
  await api(`/connections/${encodeURIComponent(connection.id)}`, "DELETE");
  changed();
}

/** The learner's connection with one mentor, if any. */
export function connectionWith(items: Connection[], mentorId: string): Connection | undefined {
  return items.find(c => c.mentor.id === mentorId);
}

/** Booking for an accepted connection keeps the course and the learner's words as the topic. */
export function bookingHrefFor(connection: Connection): string {
  const params = new URLSearchParams({ mentor: connection.mentor.id });
  if (connection.course) params.set("course", connection.course);
  if (connection.message) params.set("topic", connection.message.slice(0, 160));
  return `/booking?${params}`;
}

export const acceptedMentorIds = (items: Connection[]) =>
  new Set(items.filter(c => c.status === "accepted").map(c => c.mentor.id));

export const STATUS_TEXT: Record<ConnectionStatus, string> = {
  pending: "Waiting for reply",
  accepted: "Connected",
  declined: "Not available",
};

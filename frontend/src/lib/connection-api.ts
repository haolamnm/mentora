/**
 * Mentor connections (specs/008-mentor-connections, contract: contracts/connections-api.md).
 *
 * A learner asks to connect (a right swipe in discovery). Only after the mentor accepts
 * can the learner see that mentor's open times and book. Tri's lane is UI only: while
 * GET /api/connections is not on the server (404/405), requests are kept in this
 * browser's storage so the flow can be demonstrated by switching demo accounts in one
 * browser, and every screen says "Sample". Real responses always win, and only the
 * server can actually enforce who may book.
 */
import { ApiError, api } from "./api";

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
export type Connections = { items: Connection[]; sample: boolean };

const KEY = "mentora:sample-connections";
/** Fired in this tab whenever a connection changes, so the navbar badge and feed stay in step. */
export const CONNECTIONS_EVENT = "mentora:connections-changed";
const changed = () => { try { window.dispatchEvent(new Event(CONNECTIONS_EVENT)); } catch { /* not in a browser */ } };
const missing = (error: unknown) => error instanceof ApiError && (error.status === 404 || error.status === 405);

function readAll(): Connection[] {
  try {
    const value = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    return Array.isArray(value) ? value.filter(item => typeof item?.id === "string" && item?.learner && item?.mentor) : [];
  } catch { return []; }
}
function writeAll(items: Connection[]) {
  try { localStorage.setItem(KEY, JSON.stringify(items)); } catch { /* storage unavailable: this page only */ }
  changed();
}

/** Requests the signed-in person sent (learner) or received (mentor), newest first. */
export async function listConnections(meId: string): Promise<Connections> {
  try {
    return { items: await api<Connection[]>("/connections"), sample: false };
  } catch (error) {
    if (!missing(error)) throw error;
    const items = readAll().filter(c => c.learner.id === meId || c.mentor.id === meId);
    return { items: items.sort((a, b) => b.created_at.localeCompare(a.created_at)), sample: true };
  }
}

export async function requestConnection(me: Person, mentor: Person, message: string, course: string, sample: boolean): Promise<Connection> {
  const body = { mentor_id: mentor.id, message: message.trim().slice(0, 500), course: course.trim().slice(0, 100) };
  if (!sample) { const made = await api<Connection>("/connections", "POST", body); changed(); return made; }
  const all = readAll();
  const live = all.find(c => c.learner.id === me.id && c.mentor.id === mentor.id && c.status !== "declined");
  if (live) return live;
  const item: Connection = {
    id: `sample-${Date.now().toString(36)}`, learner: me, mentor, status: "pending",
    message: body.message, course: body.course, created_at: new Date().toISOString(), responded_at: null,
  };
  // A new request after a decline replaces the old one.
  writeAll([item, ...all.filter(c => !(c.learner.id === me.id && c.mentor.id === mentor.id))]);
  return item;
}

export async function respondToConnection(connection: Connection, accept: boolean, sample: boolean): Promise<Connection> {
  const action = accept ? "accept" : "decline";
  if (!sample) { const next = await api<Connection>(`/connections/${encodeURIComponent(connection.id)}/${action}`, "POST"); changed(); return next; }
  const next: Connection = { ...connection, status: accept ? "accepted" : "declined", responded_at: new Date().toISOString() };
  writeAll(readAll().map(c => (c.id === connection.id ? next : c)));
  return next;
}

/** Learner withdraws a pending request, or either side ends an accepted connection. */
export async function removeConnection(connection: Connection, sample: boolean): Promise<void> {
  if (!sample) { await api(`/connections/${encodeURIComponent(connection.id)}`, "DELETE"); changed(); return; }
  writeAll(readAll().filter(c => c.id !== connection.id));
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

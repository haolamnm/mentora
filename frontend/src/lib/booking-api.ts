// Booking API (UC-03, PA3 baseline in backend/mentora/features/booking). Types and calls only.
import { api } from "./api";

export type SlotState = "available" | "held" | "held_by_you" | "booked";
export type Slot = { id: string; mentor_id: string; mentor_name: string; starts_at: string; ends_at: string; state: SlotState; held_until: string | null };
export type Booking = { id: string; mentor_id: string; mentor_name: string; learner_name: string; starts_at: string; ends_at: string; topic: string; notes: string; status: "confirmed" | "cancelled"; completed: boolean };

/** Session lengths a mentor can publish. The server accepts 30–120 minutes (SlotInput). */
export const DURATIONS = [30, 60, 90, 120] as const;
/** The server holds a slot for 10 minutes (BookingRepository.hold). */
export const HOLD_MINUTES = 10;

export const listSlots = () => api<Slot[]>("/slots");
export const listBookings = () => api<Booking[]>("/bookings");
export const holdSlot = (id: string) => api<{ slot_id: string; held_until: string }>(`/slots/${encodeURIComponent(id)}/hold`, "POST", {});
export const confirmBooking = (slot_id: string, topic: string, notes: string) =>
  api<{ id: string; status: "confirmed"; workspace_id: string }>("/bookings", "POST", { slot_id, topic, notes });
export const cancelBooking = (id: string) => api<{ id: string; status: "cancelled" }>(`/bookings/${encodeURIComponent(id)}/cancel`, "POST", {});
export const publishSlot = (starts_at: string, duration_minutes: number) => api<{ id: string }>("/slots", "POST", { starts_at, duration_minutes });
export const calendarHref = (id: string) => `/api/bookings/${encodeURIComponent(id)}/calendar`;

export type SessionPhase = "now" | "upcoming" | "past";
/** Where a session belongs in "Your sessions". One that was ended is past, even before its booked time. */
export function sessionPhase(b: Pick<Booking, "starts_at" | "ends_at" | "completed">, now: number): SessionPhase {
  if (b.completed || new Date(b.ends_at).getTime() < now) return "past";
  return new Date(b.starts_at).getTime() - 15 * 60_000 <= now ? "now" : "upcoming";
}

export const minutesOf = (slot: { starts_at: string; ends_at: string }) =>
  Math.round((new Date(slot.ends_at).getTime() - new Date(slot.starts_at).getTime()) / 60_000);

/**
 * Difference between the server clock and this browser, in ms, so hold countdowns
 * use server time. A fresh hold gives the database clock exactly (held_until − 10 min);
 * otherwise the HTTP Date header of a light request is used (1 s precision).
 */
export function offsetFromHold(heldUntil: string, receivedAt: number): number {
  return new Date(heldUntil).getTime() - HOLD_MINUTES * 60_000 - receivedAt;
}

export async function serverClockOffset(): Promise<number> {
  try {
    const sent = Date.now();
    const response = await fetch("/api/health", { cache: "no-store" });
    const header = response.headers.get("date");
    if (!header) return 0;
    return new Date(header).getTime() + 500 - (sent + Date.now()) / 2;
  } catch {
    return 0;
  }
}

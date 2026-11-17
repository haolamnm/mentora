/**
 * "Kept for later" pile. There is no server endpoint for saved mentors yet, so the pile
 * lives in this browser's storage and the UI says so. Storage can be missing (private
 * mode, blocked site data); every access is guarded and the page works without it.
 */
import type { MentorResult } from "./discovery-api";

export type KeptMentor = { user_id: string; name: string; available_slots: number; booking_href: string };

const KEY = "mentora:kept-mentors";

export function readKept(): KeptMentor[] {
  try {
    const value = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    return Array.isArray(value) ? value.filter(item => typeof item?.user_id === "string" && typeof item?.name === "string") : [];
  } catch {
    return [];
  }
}

export function writeKept(kept: KeptMentor[]) {
  try { localStorage.setItem(KEY, JSON.stringify(kept)); } catch { /* storage unavailable: keep in memory only */ }
}

export function toKept(mentor: MentorResult, bookingHref: string): KeptMentor {
  return { user_id: mentor.user_id, name: mentor.name, available_slots: mentor.available_slots, booking_href: bookingHref };
}

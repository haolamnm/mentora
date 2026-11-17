import { api } from "./api";

export type User = { id: string; name: string; role: "learner" | "mentor" };
export type Booking = { id: string; topic: string; status: "confirmed" | "cancelled"; mentor_name: string; learner_name: string };
export type Point = { x: number; y: number };
export type Stroke = { points: Point[] };
export type Whiteboard = { strokes: Stroke[] };
export type Revision = {
  request_id: string; source_version: number; source_sha256: string; provider: string;
  model: string; prompt_version: string; created_at: string;
  content: { summary: string[]; plan: { day: number; task: string }[];
    quiz: { question: string; answer: string; choices: string[]; correct_index: number }[];
    flashcards: { question: string; answer: string; difficulty: string }[] };
};
export type Workspace = {
  id: string; booking_id: string; topic: string; study_brief: string;
  current_version: number; completed_at: string | null; notes: string; whiteboard: Whiteboard;
  consents: Record<string, boolean>; revisions: Revision[]; synchronization: string;
};
export type Mentor = { user_id: string; name: string; bio: string; courses: string[];
  available_slots: number; match: { score: number; label: string; matched_terms: string[];
    signals: { course_points: number; goal_points: number; availability_points: number }; credential_status: string } };

// Kept for existing imports; new code should import `api` from "@/lib/api".
export const learningApi = api;
export { ApiError } from "./api";

export type SessionBrief = { booking_id: string; goal: string; background: string; stuck_points: string; updated_by: string; updated_at: string };
export type SessionBriefInput = Pick<SessionBrief, "goal" | "background" | "stuck_points">;
// Learner saves; both participants read. A 404 on read means "no brief yet" (or not your booking).
export const saveBrief = (bookingId: string, brief: SessionBriefInput) =>
  api<SessionBrief>(`/bookings/${bookingId}/brief`, "PUT", brief);
export const readBrief = (bookingId: string) => api<SessionBrief>(`/bookings/${bookingId}/brief`);

// FG7 reviews and FG8 study progress (UC-08, UC-09). Contracts from backend
// features/reviews and features/progress (merged in #88).
import { api, ApiError } from "./api";

export type Criterion = "clarity" | "patience" | "punctuality";
export const CRITERIA: { key: Criterion; label: string; question: string; low: string; high: string }[] = [
  { key: "clarity", label: "Clarity", question: "Were the explanations easy to follow?", low: "Hard to follow", high: "Very clear" },
  { key: "patience", label: "Patience", question: "Did they give you room to ask and try?", low: "Rushed me", high: "Very patient" },
  { key: "punctuality", label: "Punctuality", question: "Did the session start and end on time?", low: "Very late", high: "On time" },
];

export type EligibleReview = { booking_id: string; topic: string; mentor_name: string; starts_at: string; ends_at: string };
export type ReviewInput = { clarity_rating: number; patience_rating: number; punctuality_rating: number; comment: string };
export type ReviewRecord = ReviewInput & { id: string; booking_id: string; learner_id: string; mentor_id: string; created_at: string };
export type Reputation = { mentor_id: string; review_count: number; clarity: number; patience: number; punctuality: number; overall: number };
export type ProgressSummary = { role: string; completed_sessions: number; study_hours: number; topics: string[]; revision_assets: number; scope: string };

/** Completed sessions this learner has not reviewed yet (403 for mentors). */
export const listEligibleReviews = () => api<EligibleReview[]>("/reviews/eligible");
export const submitReview = (bookingId: string, body: ReviewInput) =>
  api<ReviewRecord>(`/bookings/${encodeURIComponent(bookingId)}/reviews`, "POST", body);
export const getReputation = (mentorId: string) => api<Reputation>(`/mentors/${encodeURIComponent(mentorId)}/reputation`);
export const getProgress = () => api<ProgressSummary>("/progress");

/** The server says this session already has a review (one review per session). */
export const isDuplicateReview = (e: unknown) => e instanceof ApiError && e.code === "review_exists";

export function hoursText(hours: number): string {
  if (hours === 0) return "0 h";
  const h = Math.floor(hours), m = Math.round((hours - h) * 60);
  return m ? (h ? `${h} h ${m} min` : `${m} min`) : `${h} h`;
}

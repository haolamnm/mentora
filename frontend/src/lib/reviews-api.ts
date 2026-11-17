import { api } from "./api";

/** Typed client for completed-session reviews and reputation (SCRUM-87, FG7, UC-08). */
export type EligibleReview = {
  booking_id: string;
  mentor_id: string;
  topic: string;
  mentor_name: string;
  starts_at: string;
  ends_at: string;
};

export type ReviewInput = {
  clarity_rating: number;
  patience_rating: number;
  punctuality_rating: number;
  comment: string;
};

export type ReviewRecord = ReviewInput & {
  id: string;
  booking_id: string;
  learner_id: string;
  mentor_id: string;
  created_at: string;
};

export type Reputation = {
  mentor_id: string;
  review_count: number;
  clarity: number;
  patience: number;
  punctuality: number;
  overall: number;
};

export const COMMENT_LIMIT = 2000;

export const RATING_FIELDS = [
  { key: "clarity_rating", label: "Clarity", hint: "Explanations were easy to follow." },
  { key: "patience_rating", label: "Patience", hint: "Questions were welcome and answered without rushing." },
  { key: "punctuality_rating", label: "Punctuality", hint: "The session started and ended on time." },
] as const;

export type RatingKey = (typeof RATING_FIELDS)[number]["key"];

/** Only completed, un-reviewed sessions owned by the signed-in learner are returned. */
export const listEligibleReviews = () => api<EligibleReview[]>("/reviews/eligible");

export const createReview = (bookingId: string, input: ReviewInput) =>
  api<ReviewRecord>(
    `/bookings/${encodeURIComponent(bookingId)}/reviews`,
    "POST",
    input,
  );

export const getReputation = (mentorId: string) =>
  api<Reputation>(`/mentors/${encodeURIComponent(mentorId)}/reputation`);

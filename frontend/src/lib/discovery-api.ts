/**
 * Discovery client for GET /api/mentors (S4-04 / SCRUM-56).
 * Contract: docs/pa4-implementation/api-contracts.md → "Discovery / profile".
 */
import { api } from "./api";

export type MentorResult = {
  user_id: string;
  name: string;
  bio: string;
  courses: string[];
  subjects: string[];
  school_level: string;
  /**
   * Fields below are requested from the profile/reputation owners (see
   * specs/003-connected-discovery-auth-ui/contracts/mentor-card.md). They are optional
   * because GET /api/mentors does not return them yet; the UI fills gaps with
   * clearly labelled sample data (src/lib/mentor-preview.ts).
   */
  headline?: string;
  experience?: string;
  languages?: string[];
  avatar_url?: string | null;
  member_since?: string;
  track_record?: TrackRecord;
  available_slots: number;
  match: {
    strategy: string;
    score: number;
    label: string;
    matched_terms: string[];
    credential_status: string;
    signals: { course_points: number; goal_points: number; availability_points: number };
    /** Requested from S4-11; absent today, so the client uses the stored-profile-v1 weights. */
    max_points?: { goal: number; course: number; availability: number };
  };
};

export type TrackRecord = {
  sessions_completed: number;
  learners_helped: number;
  returning_learners: number;
  hours_taught: number;
  bookings_last_30_days: number;
};

export type MentorResults = {
  items: MentorResult[];
  total: number;
  limit: number;
  offset: number;
  strategy: string;
};

export type DiscoveryQuery = { course: string; subject: string; level: string; goal: string };

export const EMPTY_QUERY: DiscoveryQuery = { course: "", subject: "", level: "", goal: "" };
export const PAGE_SIZE = 10;

/** Free-text needs offered as a starting point; anyone can write their own. */
export const EXAMPLE_NEEDS = [
  "AVL tree rotations before my exam",
  "Đạo hàm lớp 12",
  "IELTS speaking part 2",
  "Writing a scholarship essay",
];

const LIMITS: Record<keyof DiscoveryQuery, number> = { course: 100, subject: 100, level: 80, goal: 500 };

export function queryFromSearch(search: string): DiscoveryQuery {
  const params = new URLSearchParams(search);
  const read = (key: keyof DiscoveryQuery) => (params.get(key) ?? "").slice(0, LIMITS[key]);
  return { course: read("course"), subject: read("subject"), level: read("level"), goal: read("goal") };
}

/** Only non-empty, trimmed filters are sent or written to the URL. */
export function queryToParams(query: DiscoveryQuery): URLSearchParams {
  const params = new URLSearchParams();
  for (const key of Object.keys(LIMITS) as (keyof DiscoveryQuery)[]) {
    const value = query[key].trim();
    if (value) params.set(key, value);
  }
  return params;
}

export function hasFilters(query: DiscoveryQuery): boolean {
  return queryToParams(query).toString() !== "";
}

export async function searchMentors(query: DiscoveryQuery, offset = 0, limit = PAGE_SIZE): Promise<MentorResults> {
  const params = queryToParams(query);
  params.set("limit", String(limit));
  params.set("offset", String(offset));
  return api<MentorResults>(`/mentors?${params}`);
}

/** Booking handoff keeps the selected mentor and course context (used again by S4-13). */
export function bookingHref(mentor: MentorResult, query: DiscoveryQuery): string {
  const params = new URLSearchParams({ mentor: mentor.user_id });
  if (query.course.trim()) params.set("course", query.course.trim());
  // The learner's own words become the suggested session topic on the booking screen.
  if (query.goal.trim()) params.set("topic", query.goal.trim().slice(0, 160));
  return `/booking?${params}`;
}

export const levelText = (level: string) => level === "high_school" ? "High school" : level === "university" ? "University" : "Level not given";

export function credentialText(status: string): string {
  switch (status) {
    case "verified":
    case "approved": return "Credentials reviewed by an administrator";
    case "pending": return "Credential review pending";
    case "rejected": return "Credentials not accepted";
    default: return "Credentials not verified by Mentora";
  }
}

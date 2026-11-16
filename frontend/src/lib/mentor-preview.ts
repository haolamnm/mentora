/**
 * UI mock layer for mentor-card details the backend does not return yet.
 *
 * Tri's lane is UI/UX only: real data comes from GET /api/mentors; any field the API
 * does not provide yet is filled here with SAMPLE values so the design can be reviewed
 * and the backend owners can see what to build (contract:
 * specs/003-connected-discovery-auth-ui/contracts/mentor-card.md).
 * Every sample value is flagged so the card labels it "Sample". As soon as the API
 * returns a field, the real value wins and the label disappears.
 */
import type { MentorResult, TrackRecord } from "./discovery-api";

/** Weights of the stored-profile-v1 strategy on main (course 60 + goal 30 + availability 10). */
export const STORED_PROFILE_WEIGHTS = { course: 60, goal: 30, availability: 10 };

export type MentorView = Omit<MentorResult, "member_since" | "match"> & {
  headline: string;
  experience: string;
  languages: string[];
  avatar_url: string | null;
  member_since: string | null;
  track_record: TrackRecord;
  match: MentorResult["match"] & { max_points: { goal: number; course: number; availability: number } };
  /** Which parts are sample data rather than API data. */
  sample: { profile: boolean; record: boolean };
};

const SAMPLE_PROFILES: Record<string, { headline: string; experience: string; languages: string[] }> = {
  "mentor-hao": {
    headline: "Third-year computer science student",
    experience: "Passed CS162 with an A, then helped classmates review trees and graphs in study groups for two semesters.",
    languages: ["Vietnamese", "English"],
  },
};

function hash(id: string): number {
  let value = 0;
  for (const ch of id) value = (value * 31 + ch.charCodeAt(0)) >>> 0;
  return value;
}

function sampleProfile(mentor: MentorResult) {
  const known = SAMPLE_PROFILES[mentor.user_id];
  if (known) return known;
  const subject = mentor.subjects[0] ?? "their subject";
  const level = mentor.school_level === "high_school" ? "High-school" : "University";
  return {
    headline: `${level} mentor in ${subject}`,
    experience: `Sample text: has studied ${mentor.courses.map(c => c.toUpperCase()).join(", ") || subject} and helps others prepare for exams.`,
    languages: ["Vietnamese"],
  };
}

function sampleRecord(id: string): TrackRecord {
  const h = hash(id);
  const sessions = h % 4 === 0 ? 0 : 3 + (h % 40);
  const learners = sessions ? Math.max(1, Math.round(sessions * 0.6)) : 0;
  return {
    sessions_completed: sessions,
    learners_helped: learners,
    returning_learners: sessions ? Math.round(learners * 0.3) : 0,
    hours_taught: sessions,
    bookings_last_30_days: sessions ? 1 + (h % 6) : h % 2,
  };
}

export function toMentorView(mentor: MentorResult): MentorView {
  const hasProfile = mentor.headline !== undefined && mentor.experience !== undefined && mentor.languages !== undefined;
  const profile = hasProfile
    ? { headline: mentor.headline!, experience: mentor.experience!, languages: mentor.languages! }
    : sampleProfile(mentor);
  return {
    ...mentor,
    ...profile,
    avatar_url: mentor.avatar_url ?? null,
    member_since: mentor.member_since ?? null,
    track_record: mentor.track_record ?? sampleRecord(mentor.user_id),
    match: { ...mentor.match, max_points: mentor.match.max_points ?? STORED_PROFILE_WEIGHTS },
    sample: { profile: !hasProfile, record: !mentor.track_record },
  };
}

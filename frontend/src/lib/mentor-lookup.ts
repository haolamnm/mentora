import { ApiError, api } from "./api";
import { EMPTY_QUERY, searchMentors, type MentorResult } from "./discovery-api";

/** GET /api/mentors/{id} (S4-06) returns the profile without search ranking. */
type ProfileResult = Omit<MentorResult, "match" | "available_slots"> & {
  match?: MentorResult["match"];
  available_slots?: number;
  credential_status?: string;
};

/** A profile read by id has no relevance score; give it a neutral one so cards render. */
export function withNeutralMatch(profile: ProfileResult): MentorResult {
  const credential = profile.credential_status ?? profile.match?.credential_status ?? "unverified";
  return {
    ...profile,
    available_slots: profile.available_slots ?? 0,
    match: profile.match
      ? { ...profile.match, credential_status: credential }
      : {
        strategy: "profile", score: 0, label: "Profile", matched_terms: [], credential_status: credential,
        signals: { course_points: 0, goal_points: 0, availability_points: 0 },
      },
  };
}

/**
 * A published mentor by id, or null if hidden/removed. Uses GET /api/mentors/{id}
 * where the server has it (S4-06); otherwise finds the published profile through search.
 */
export async function findMentor(id: string): Promise<MentorResult | null> {
  try {
    return withNeutralMatch(await api<ProfileResult>(`/mentors/${encodeURIComponent(id)}`));
  } catch (error) {
    if (!(error instanceof ApiError) || (error.status !== 404 && error.status !== 405)) throw error;
    // 404 with a code means the server answered "no such published mentor".
    if (error.status === 404 && error.code) return null;
  }
  for (let offset = 0; offset < 500; offset += 50) {
    const page = await searchMentors(EMPTY_QUERY, offset, 50);
    const found = page.items.find(item => item.user_id === id);
    if (found || offset + 50 >= page.total) return found ?? null;
  }
  return null;
}

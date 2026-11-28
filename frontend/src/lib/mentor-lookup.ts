import { ApiError, api } from "./api";
import { EMPTY_QUERY, searchMentors, type MentorResult } from "./discovery-api";

/**
 * A published mentor by id, or null if hidden/removed. Uses GET /api/mentors/{id};
 * the server returns the same stored profile details and neutral match envelope.
 */
export async function findMentor(id: string): Promise<MentorResult | null> {
  try {
    return await api<MentorResult>(`/mentors/${encodeURIComponent(id)}`);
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

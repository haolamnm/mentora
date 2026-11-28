import type { MentorResult } from "./discovery-api";

/** Discovery/profile values come from the API as stored data. No client samples. */
export type MentorView = MentorResult;

export function toMentorView(mentor: MentorResult): MentorView {
  return mentor;
}

/**
 * Profile trust level (Tri's UI review, 17 Nov). Derived only from data the server already
 * returns: the public credential status (verified / pending / rejected / unverified) and the
 * review reputation (count + overall average). Nothing here is stored or invented.
 *
 * Grades must be checked before reviews can raise the level, so a profile cannot look
 * trusted on ratings alone.
 */
export type TrustInput = { credential_status: string; review_count?: number | null; overall?: number | null };

export const TRUST_LEVELS = [
  { key: "new", label: "New mentor", rule: "Profile set up" },
  { key: "checked", label: "Grades checked", rule: "The Mentora team checked grade evidence" },
  { key: "reviewed", label: "Well reviewed", rule: "3+ reviews, average 4.0 or higher" },
  { key: "trusted", label: "Trusted mentor", rule: "10+ reviews, average 4.5 or higher" },
] as const;

export type TrustLevel = 0 | 1 | 2 | 3;

export function trustLevel({ credential_status, review_count, overall }: TrustInput): TrustLevel {
  const checked = credential_status === "verified" || credential_status === "approved";
  if (!checked) return 0;
  const count = review_count ?? 0;
  const avg = overall ?? 0;
  if (count >= 10 && avg >= 4.5) return 3;
  if (count >= 3 && avg >= 4.0) return 2;
  return 1;
}

/** What the mentor should do next, in their own view. */
export function nextStep(input: TrustInput): string {
  const level = trustLevel(input);
  if (level === 0) {
    if (input.credential_status === "pending") return "Your evidence is with the Mentora team. Most checks take a day or two.";
    if (input.credential_status === "rejected") return "The team could not accept your last evidence. Send a clearer transcript or certificate.";
    return "Send a transcript, grade report or certificate so the Mentora team can check your grades.";
  }
  const count = input.review_count ?? 0;
  if (level === 1) return `Finish sessions and ask learners to rate them: ${Math.max(0, 3 - count)} more review${3 - count === 1 ? "" : "s"} with a 4.0+ average to reach Well reviewed.`;
  if (level === 2) return `${Math.max(0, 10 - count)} more reviews with a 4.5+ average to become a Trusted mentor.`;
  return "Highest level. Keep sessions on time to stay here.";
}

/** Short status for the level-0 step, which depends on where the evidence is. */
export function checkState(status: string): "none" | "pending" | "rejected" | "done" {
  if (status === "verified" || status === "approved") return "done";
  if (status === "pending") return "pending";
  if (status === "rejected") return "rejected";
  return "none";
}

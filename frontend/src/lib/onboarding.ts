/**
 * Client-side onboarding helpers (S4-03). The server validates again; these only give
 * instant feedback, one step at a time.
 *
 * Need-first (Tri's vision): a learner describes what they need in their own words; a
 * mentor lists what they can help with as free tags. Course codes are optional: tags that
 * look like a code (CS162, MTH 251, CSC13002) go to `courses`, everything else to `subjects`.
 */
export type OnboardingErrors = Partial<Record<"role" | "display_name" | "help" | "bio" | "need" | "evidence", string>>;

export const NAME_LIMIT = 80;
export const TAG_LIMIT = 20;
export const BIO_LIMIT = 2000;
export const NEED_LIMIT = 500;

/** Course-code shape: 2–6 letters, optional space, 2–5 digits, optional letter. */
const CODE = /^[A-Za-z]{2,6}\s?\d{2,5}[A-Za-z]?$/;
export const looksLikeCourse = (tag: string) => CODE.test(tag.trim());

export function splitHelpTags(tags: string[]): { courses: string[]; subjects: string[] } {
  const courses: string[] = [], subjects: string[] = [];
  for (const raw of tags) {
    const tag = raw.trim();
    if (!tag) continue;
    if (looksLikeCourse(tag)) courses.push(tag.replace(/\s+/, "").toUpperCase());
    else subjects.push(tag);
  }
  return { courses, subjects };
}

/** Turns typed text into tags on comma or Enter; trims, drops duplicates (case-insensitive). */
export function addTags(current: string[], typed: string): string[] {
  const next = [...current];
  for (const part of typed.split(/[,\n;]/)) {
    const raw = part.trim().slice(0, 100);
    const tag = looksLikeCourse(raw) ? raw.replace(/\s+/, "").toUpperCase() : raw;
    if (tag && !next.some(t => t.toLowerCase() === tag.toLowerCase())) next.push(tag);
  }
  return next.slice(0, TAG_LIMIT);
}

export function validateWho(values: { role: string; display_name: string }): OnboardingErrors {
  const errors: OnboardingErrors = {};
  if (values.role !== "learner" && values.role !== "mentor") errors.role = "Choose whether you want to learn or to mentor.";
  const name = values.display_name.trim();
  if (!name) errors.display_name = "Enter the name other people will see.";
  else if (name.length > NAME_LIMIT) errors.display_name = `Use ${NAME_LIMIT} characters or fewer.`;
  return errors;
}

export function validateMentor(values: { help: string[]; bio: string }): OnboardingErrors {
  const errors: OnboardingErrors = {};
  if (values.help.length === 0) errors.help = "Add at least one thing you can help with, like “AVL trees” or “IELTS speaking”.";
  if (values.bio.length > BIO_LIMIT) errors.bio = "Keep this under 2,000 characters.";
  return errors;
}

export function validateNeed(need: string): OnboardingErrors {
  return need.length > NEED_LIMIT ? { need: `Keep it under ${NEED_LIMIT} characters.` } : {};
}

/** Where a new learner lands: their need goes straight into discovery, if discovery is where they were going. */
export function learnerDestination(next: string, need: string, course: string): string {
  const [path] = next.split("?");
  if (path !== "/discover" || (!need.trim() && !course.trim())) return next;
  const params = new URLSearchParams(next.includes("?") ? next.split("?")[1] : "");
  if (need.trim()) params.set("goal", need.trim());
  if (course.trim()) params.set("course", course.trim().toUpperCase());
  return `/discover?${params.toString()}`;
}

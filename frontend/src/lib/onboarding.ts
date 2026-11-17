/** Client-side onboarding validation (S4-03). The server validates again; this only gives instant feedback. */
import { parseTags } from "./session";

export type OnboardingErrors = Partial<Record<"role" | "display_name" | "school_level" | "courses" | "bio", string>>;

export function validateOnboarding(values: { role: string; display_name: string; school_level: string; courses: string; bio: string }): OnboardingErrors {
  const errors: OnboardingErrors = {};
  if (values.role !== "learner" && values.role !== "mentor") errors.role = "Choose whether you want to learn or to mentor.";
  const name = values.display_name.trim();
  if (!name) errors.display_name = "Enter the name other students will see.";
  else if (name.length > 80) errors.display_name = "Use 80 characters or fewer.";
  if (values.school_level !== "high_school" && values.school_level !== "university") errors.school_level = "Choose your school level.";
  if (values.role === "mentor") {
    const courses = parseTags(values.courses);
    if (courses.length === 0) errors.courses = "Add at least one course you can mentor, e.g. CS162.";
    else if (courses.length > 20 || courses.some(c => c.length > 100)) errors.courses = "Use up to 20 courses of at most 100 characters each.";
    if (values.bio.length > 2000) errors.bio = "Keep your biography under 2,000 characters.";
  }
  return errors;
}

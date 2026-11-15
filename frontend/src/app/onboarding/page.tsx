"use client";

/**
 * UC-01 first-sign-in onboarding (S4-03, SCRUM-55).
 * Shown only to accounts the server marks `status: "pending"`. Learner or mentor only:
 * admin is never offered and the server rejects it independently (422).
 */
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import styles from "@/components/auth/auth.module.css";
import { grotesk } from "@/lib/fonts";
import { ApiError } from "@/lib/learning-api";
import {
  completeOnboarding, homeFor, isUnauthenticated, isExpired, loadSession, loginHref, needsOnboarding,
  parseTags, safeNext, saveMentorProfile, type SchoolLevel, type SelfServiceRole, type SessionUser,
} from "@/lib/session";
import { validateOnboarding, type OnboardingErrors as Errors } from "@/lib/onboarding";

export default function OnboardingPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [next, setNext] = useState("/discover");
  const [role, setRole] = useState<SelfServiceRole | "">("");
  const [displayName, setDisplayName] = useState("");
  const [level, setLevel] = useState<SchoolLevel | "">("");
  const [courses, setCourses] = useState("");
  const [subjects, setSubjects] = useState("");
  const [bio, setBio] = useState("");
  const [headline, setHeadline] = useState("");
  const [experience, setExperience] = useState("");
  const [languages, setLanguages] = useState("");
  const [publish, setPublish] = useState(true);
  const [errors, setErrors] = useState<Errors>({});
  const [formError, setFormError] = useState("");
  const [loadError, setLoadError] = useState("");
  const [pending, setPending] = useState(false);

  useEffect(() => {
    let alive = true;
    (async () => {
      const target = safeNext(new URLSearchParams(location.search).get("next"));
      setNext(target);
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) { router.replace(loginHref(`/onboarding?next=${encodeURIComponent(target)}`, session.expired ? "expired" : "signin")); return; }
        if (!needsOnboarding(session.user)) { router.replace(safeNext(target, homeFor(session.user))); return; }
        setUser(session.user); setDisplayName(session.user.name ?? "");
      } catch (error) {
        if (alive) setLoadError((error as Error).message);
      }
    })();
    return () => { alive = false; };
  }, [router]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setFormError("");
    const found = validateOnboarding({ role, display_name: displayName, school_level: level, courses, bio });
    setErrors(found);
    if (Object.keys(found).length) {
      const first = Object.keys(found)[0];
      document.getElementById(`field-${first}`)?.focus();
      return;
    }
    setPending(true);
    try {
      const result = await completeOnboarding({ role: role as SelfServiceRole, school_level: level as SchoolLevel, display_name: displayName.trim(), next });
      if (role === "mentor") {
        await saveMentorProfile({ bio: bio.trim(), courses: parseTags(courses), subjects: parseTags(subjects), school_level: level, published: publish, headline: headline.trim(), experience: experience.trim(), languages: parseTags(languages) });
      }
      router.replace(safeNext(result.redirect_to || next, homeFor(result.user)));
    } catch (error) {
      if (isUnauthenticated(error)) { router.replace(loginHref(`/onboarding?next=${encodeURIComponent(next)}`, isExpired(error) ? "expired" : "signin")); return; }
      if (error instanceof ApiError && error.code === "already_onboarded") { router.replace(safeNext(next)); return; }
      setFormError((error as Error).message);
      setPending(false);
    }
  }

  const invalid = (key: keyof Errors) => (errors[key] ? { "aria-invalid": true, "aria-describedby": `error-${key}` } : {});
  const fieldError = (key: keyof Errors) => errors[key] && <span id={`error-${key}`} className={styles.fieldError}>{errors[key]}</span>;

  if (loadError) {
    return <div className={`${styles.page} ${grotesk.className}`}><div role="alert" className={styles.alert}>{loadError} <button onClick={() => location.reload()} style={{ marginTop: 10 }}>Try again</button></div></div>;
  }
  if (!user) return <div className={`${styles.page} ${grotesk.className}`}><p className={styles.muted} aria-busy="true">Checking your account…</p></div>;

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={styles.grid}>
        <section>
          <h1>One more step before you start</h1>
          <p className={styles.lead}>Tell us how you will use Mentora. You can start as a learner and apply to mentor later.</p>
          <p className={styles.muted}>Signed in as {user.email || user.name}. Administrator access is only granted by the Mentora team.</p>
        </section>

        <form className={`${styles.card} ${styles.form}`} onSubmit={e => void submit(e)} noValidate aria-labelledby="onboarding-title">
          <h2 id="onboarding-title">Set up your account</h2>
          {formError && <p role="alert" className={styles.alert}>{formError}</p>}

          <fieldset aria-describedby={errors.role ? "error-role" : undefined}>
            <legend>How will you use Mentora?</legend>
            <div className={styles.roles}>
              <label className={styles.role}>
                <input id="field-role" type="radio" name="role" value="learner" checked={role === "learner"} onChange={() => setRole("learner")} />
                <strong>Learn</strong><span>Find a mentor for a course and book study sessions.</span>
              </label>
              <label className={styles.role}>
                <input type="radio" name="role" value="mentor" checked={role === "mentor"} onChange={() => setRole("mentor")} />
                <strong>Mentor</strong><span>Teach courses you did well in and choose when you are free.</span>
              </label>
            </div>
            {fieldError("role")}
          </fieldset>

          <label>Display name
            <input id="field-display_name" type="text" value={displayName} maxLength={80} autoComplete="name" onChange={e => setDisplayName(e.target.value)} {...invalid("display_name")} />
            {fieldError("display_name")}
          </label>

          <label>School level
            <select id="field-school_level" value={level} onChange={e => setLevel(e.target.value as SchoolLevel | "")} {...invalid("school_level")}>
              <option value="">Choose…</option>
              <option value="high_school">High school</option>
              <option value="university">University</option>
            </select>
            {fieldError("school_level")}
          </label>

          {role === "mentor" && (
            <div className={styles.mentorFields}>
              <label>Courses you can mentor
                <input id="field-courses" type="text" value={courses} placeholder="CS162, MTH251" onChange={e => setCourses(e.target.value)} {...invalid("courses")} />
                <span className={styles.muted}>Separate with commas.</span>
                {fieldError("courses")}
              </label>
              <label>Subjects <span className={styles.optional}>(optional)</span>
                <input type="text" value={subjects} placeholder="computer science, discrete math" onChange={e => setSubjects(e.target.value)} />
              </label>
              <label>One line about you <span className={styles.optional}>(optional)</span>
                <input type="text" maxLength={120} value={headline} placeholder="Third-year computer science student at HCMUS" onChange={e => setHeadline(e.target.value)} />
              </label>
              <label>Your experience <span className={styles.optional}>(optional)</span>
                <textarea rows={3} maxLength={1000} value={experience} placeholder="Results, awards, tutoring or teaching-assistant work. Learners see this as written by you." onChange={e => setExperience(e.target.value)} />
              </label>
              <label>Languages you teach in <span className={styles.optional}>(optional)</span>
                <input type="text" value={languages} placeholder="Vietnamese, English" onChange={e => setLanguages(e.target.value)} />
              </label>
              <label>Short biography <span className={styles.optional}>(optional)</span>
                <textarea id="field-bio" rows={4} maxLength={2000} value={bio} onChange={e => setBio(e.target.value)} {...invalid("bio")} />
                {fieldError("bio")}
              </label>
              <label className={styles.check}>
                <input type="checkbox" checked={publish} onChange={e => setPublish(e.target.checked)} />
                <span>Show my profile in mentor search. It says “not verified” until an administrator checks my grades.</span>
              </label>
            </div>
          )}

          <button type="submit" className={styles.primary} disabled={pending}>{pending ? "Saving…" : "Continue"}</button>
        </form>
      </div>
    </div>
  );
}

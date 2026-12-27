"use client";

/**
 * UC-01 first-sign-in onboarding (S4-03, SCRUM-55), need-first.
 *
 * Three short steps instead of one long form: why you are here, what to call you, and
 * then in your own words what you need (learner) or what you can help with (mentor).
 * Mentors get a fourth step once their account exists: send grade evidence for the
 * Mentora team to check (POST /mentors/me/credentials), or skip and do it later.
 * The card on the left is the one other people will see and fills in as you type.
 * Learner or mentor only: admin is never offered and the server rejects it (422).
 * Course codes are optional everywhere; the learner's need is carried into /discover.
 */
import { useRouter } from "next/navigation";
import { FormEvent, KeyboardEvent, useEffect, useRef, useState } from "react";
import styles from "@/components/auth/auth.module.css";
import o from "@/components/auth/onboarding.module.css";
import { grotesk } from "@/lib/fonts";
import { submitCredential, type CredentialKind } from "@/lib/credentials-api";
import { ApiError } from "@/lib/learning-api";
import {
  addTags, BIO_LIMIT, learnerDestination, NAME_LIMIT, NEED_LIMIT, splitHelpTags,
  validateMentor, validateNeed, validateWho, type OnboardingErrors as Errors,
} from "@/lib/onboarding";
import {
  completeOnboarding, homeFor, isUnauthenticated, isExpired, loadSession, loginHref, needsOnboarding,
  safeNext, saveMentorProfile, type SchoolLevel, type SelfServiceRole, type SessionUser,
} from "@/lib/session";

type Step = 1 | 2 | 3 | 4;
type Level = SchoolLevel | "none" | "";
const LEVELS: { value: Level; label: string }[] = [
  { value: "high_school", label: "School" },
  { value: "university", label: "University" },
  { value: "none", label: "Not in school right now" },
];
const NEED_EXAMPLES = ["AVL tree rotations before my exam", "Speaking practice for IELTS", "Getting started with React"];
const HELP_EXAMPLES = ["AVL trees", "CS162", "IELTS speaking", "Calculus", "React"];
const STEP_NAMES = ["Why you're here", "Your name", "In your words"];
const MENTOR_STEPS = ["Why here", "Your name", "Your words", "Verify"];
const EVIDENCE_KINDS: { value: CredentialKind; label: string; hint: string }[] = [
  { value: "degree", label: "Transcript or grade report", hint: "Shows the grade you got in a course" },
  { value: "certificate", label: "Certificate", hint: "IELTS, olympiad, online course…" },
  { value: "experience", label: "Tutoring or TA experience", hint: "Where, when and what you taught" },
];
const EVIDENCE_MIN = 3;
function Initials({ name }: { name: string }) {
  const words = name.trim().split(/\s+/).filter(Boolean);
  const text = ((words[0]?.[0] ?? "") + (words.length > 1 ? words[words.length - 1][0] : "")).toUpperCase() || "?";
  return <span className={o.initials} aria-hidden="true">{text}</span>;
}
const levelText = (level: Level) => LEVELS.find(l => l.value === level && level !== "none")?.label ?? "";

function Preview({ role, name, level, need, course, help, bio, publish }: {
  role: SelfServiceRole | ""; name: string; level: Level; need: string; course: string; help: string[]; bio: string; publish: boolean;
}) {
  const shown = name.trim() || "Your name";
  if (!role) {
    return (
      <div className={`${o.preview} ${o.blank}`} data-testid="onboarding-preview" data-kind="blank">
        <span className={o.tab}>Your card</span>
        <p>Answer three short questions. This card fills in as you go, and it&rsquo;s what other people on Mentora will see.</p>
      </div>
    );
  }
  if (role === "learner") {
    return (
      <div className={o.preview} data-testid="onboarding-preview" data-kind="learner">
        <span className={o.tab}>Looking for help</span>
        <div className={o.who}>
          <Initials name={name} />
          <div><strong>{shown}</strong>{levelText(level) && <span>{levelText(level)}</span>}</div>
        </div>
        <p className={need.trim() ? o.need : `${o.need} ${o.placeholder}`}>{need.trim() || "What you need help with goes here, in your own words."}</p>
        {course.trim() && <ul className={o.chips}><li>{course.trim().toUpperCase()}</li></ul>}
        <p className={o.caption}>Mentora deals you mentors who fit this, one at a time. A mentor sees it only when you ask to connect.</p>
      </div>
    );
  }
  return (
    <div className={o.preview} data-testid="onboarding-preview" data-kind="mentor">
      <span className={o.tab}>Can help with</span>
      <div className={o.who}>
        <Initials name={name} />
        <div><strong>{shown}</strong><span>{[levelText(level), "Grades not checked yet"].filter(Boolean).join(" · ")}</span></div>
      </div>
      {help.length ? <ul className={o.chips}>{help.map(t => <li key={t}>{t}</li>)}</ul>
        : <p className={`${o.need} ${o.placeholder}`}>The things you can help with show up here.</p>}
      {bio.trim() && <p className={o.bio}>&ldquo;{bio.trim()}&rdquo;</p>}
      <p className={o.caption}>{publish ? "Learners who describe a need like yours will see this card in Find a mentor." : "Hidden for now. You can show it later from your profile."}</p>
    </div>
  );
}

export default function OnboardingPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [ticket, setTicket] = useState("");
  const [next, setNext] = useState("/discover");
  const [step, setStep] = useState<Step>(1);
  const [role, setRole] = useState<SelfServiceRole | "">("");
  const [displayName, setDisplayName] = useState("");
  const [level, setLevel] = useState<Level>("");
  const [need, setNeed] = useState("");
  const [course, setCourse] = useState("");
  const [help, setHelp] = useState<string[]>([]);
  const [draftTag, setDraftTag] = useState("");
  const [bio, setBio] = useState("");
  const [publish, setPublish] = useState(true);
  const [errors, setErrors] = useState<Errors>({});
  const [formError, setFormError] = useState("");
  const [loadError, setLoadError] = useState("");
  const [pending, setPending] = useState(false);
  const [kind, setKind] = useState<CredentialKind>("degree");
  const [evidence, setEvidence] = useState("");
  const [after, setAfter] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    let alive = true;
    (async () => {
      const params = new URLSearchParams(location.search);
      const target = safeNext(params.get("next"));
      const suppliedTicket = params.get("ticket") ?? "";
      setNext(target);
      const destination = new URL(target, location.origin);
      if (destination.pathname === "/discover") {
        setNeed(destination.searchParams.get("goal") ?? "");
        setCourse(destination.searchParams.get("course") ?? "");
      }
      setTicket(suppliedTicket);
      if (suppliedTicket) {
        if (!alive) return;
        // A Google callback has no session yet: the one-time ticket is the proof.
        setUser({ id: "", name: "", role: "learner", status: "pending", email: null });
        return;
      }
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

  // Move focus to the new question so keyboard and screen-reader users land on it.
  const firstRender = useRef(true);
  useEffect(() => {
    if (firstRender.current) { firstRender.current = false; return; }
    heading.current?.focus();
  }, [step]);

  function fail(found: Errors) {
    setErrors(found);
    const first = Object.keys(found)[0];
    if (first) document.getElementById(`field-${first}`)?.focus();
    return Object.keys(found).length > 0;
  }

  function commitDraft() {
    if (!draftTag.trim()) return help;
    const tags = addTags(help, draftTag);
    setHelp(tags); setDraftTag("");
    if (errors.help) setErrors(e => ({ ...e, help: undefined }));
    return tags;
  }

  function onTagKey(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "Enter" || event.key === ",") { event.preventDefault(); commitDraft(); }
    else if (event.key === "Backspace" && !draftTag && help.length) setHelp(help.slice(0, -1));
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setFormError("");
    if (step === 1) {
      if (!fail(role ? {} : { role: "Choose whether you want to learn or to mentor." })) setStep(2);
      return;
    }
    if (step === 4) {
      if (evidence.trim().length < EVIDENCE_MIN) { fail({ evidence: "Paste a link or describe your evidence, or choose Skip for now." }); return; }
      setPending(true);
      try {
        await submitCredential(kind, evidence.trim());
        router.replace(after);
      } catch (error) {
        setFormError((error as Error).message);
        setPending(false);
      }
      return;
    }
    if (step === 2) {
      if (!fail(validateWho({ role, display_name: displayName }))) { setErrors({}); setStep(3); }
      return;
    }
    const tags = role === "mentor" ? commitDraft() : help;
    if (fail(role === "mentor" ? validateMentor({ help: tags, bio }) : validateNeed(need))) return;

    setPending(true);
    try {
      const school = level === "high_school" || level === "university" ? level : null;
      const destination = role === "learner" ? learnerDestination(next, need, course) : next;
      const result = await completeOnboarding({ role: role as SelfServiceRole, school_level: school, display_name: displayName.trim(), next: role === "learner" ? undefined : destination, ticket: ticket || undefined });
      if (role === "mentor") {
        const { courses, subjects } = splitHelpTags(tags);
        await saveMentorProfile({ bio: bio.trim(), courses, subjects, school_level: school ?? "", published: publish });
        // The account exists now; evidence is a separate, skippable step.
        setAfter(safeNext(result.redirect_to || next, homeFor(result.user)));
        setErrors({}); setPending(false); setStep(4);
        return;
      }
      router.replace(safeNext(role === "learner" ? destination : result.redirect_to || next, homeFor(result.user)));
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

  const mentor = role === "mentor";
  const finishLabel = pending ? "Saving…" : mentor ? "Save and continue" : need.trim() ? "Show me mentors" : "Skip and browse mentors";
  const stepNames = mentor ? MENTOR_STEPS : STEP_NAMES;

  return (
    <div className={`${styles.page} ${grotesk.className}`}>
      <div className={o.layout}>
        <aside className={o.side} aria-label="Preview of your card">
          <p className={o.hello}>Welcome to Mentora.</p>
          <Preview role={role} name={displayName} level={level} need={need} course={course} help={help} bio={bio} publish={publish} />
          <p className={styles.muted}>
            {ticket ? "Google verified this account." : user.email ? `Signed in as ${user.email}.` : ""} Administrator access is only granted by the Mentora team.
          </p>
        </aside>

        <form className={`${styles.card} ${o.form}`} onSubmit={e => void submit(e)} noValidate aria-labelledby="step-title" data-testid="onboarding-step" data-step={step}>
          <ol className={o.steps} aria-label="Setup progress">
            {stepNames.map((name, i) => (
              <li key={name} aria-current={step === i + 1 ? "step" : undefined} className={step > i + 1 ? o.stepDone : undefined}>
                <span>{i + 1}</span>{name}
              </li>
            ))}
          </ol>
          {formError && <p role="alert" className={styles.alert}>{formError}</p>}

          {step === 1 && (
            <fieldset className={o.fieldset} aria-describedby={errors.role ? "error-role" : undefined}>
              <legend><h1 id="step-title" ref={heading} tabIndex={-1}>What brings you to Mentora?</h1></legend>
              <div className={o.choices}>
                <label className={o.choice}>
                  <input id="field-role" type="radio" name="role" value="learner" checked={role === "learner"} onChange={() => { setRole("learner"); setErrors({}); }} />
                  <strong>I&rsquo;m stuck on something</strong>
                  <span>Describe what you need. Mentora finds people who have been there, and you book a session with one.</span>
                </label>
                <label className={o.choice}>
                  <input type="radio" name="role" value="mentor" checked={role === "mentor"} onChange={() => { setRole("mentor"); setErrors({}); }} />
                  <strong>I can help someone</strong>
                  <span>Share what you&rsquo;re good at and choose when you&rsquo;re free. Learners ask to connect first.</span>
                </label>
              </div>
              {fieldError("role")}
              <p className={o.hint}>You can start as a learner and apply to mentor later.</p>
            </fieldset>
          )}

          {step === 2 && (
            <div className={o.fieldset}>
              <h1 id="step-title" ref={heading} tabIndex={-1}>What should people call you?</h1>
              <label className={o.field}>Display name
                <input id="field-display_name" type="text" value={displayName} maxLength={NAME_LIMIT} autoComplete="name" onChange={e => setDisplayName(e.target.value)} {...invalid("display_name")} />
                {fieldError("display_name")}
              </label>
              <fieldset className={o.field}>
                <legend>Where are you studying? <span className={styles.optional}>(optional)</span></legend>
                <div className={o.pills}>
                  {LEVELS.map(l => (
                    <label key={l.value} className={o.pill}>
                      <input type="radio" name="level" value={l.value} checked={level === l.value} onChange={() => setLevel(l.value)} />
                      <span>{l.label}</span>
                    </label>
                  ))}
                </div>
              </fieldset>
            </div>
          )}

          {step === 3 && !mentor && (
            <div className={o.fieldset}>
              <h1 id="step-title" ref={heading} tabIndex={-1}>What do you need help with?</h1>
              <label className={o.field}>Say it the way you&rsquo;d tell a friend
                <textarea id="field-need" rows={4} maxLength={NEED_LIMIT} value={need} onChange={e => setNeed(e.target.value)} {...invalid("need")}
                  placeholder="e.g. I keep mixing up left and right rotations in AVL trees, and my exam is on Friday." />
                {fieldError("need")}
              </label>
              <div className={o.examples} role="group" aria-label="Examples">
                {NEED_EXAMPLES.map(text => <button key={text} type="button" onClick={() => setNeed(text)}>{text}</button>)}
              </div>
              <label className={o.field}><span>Course code, if it belongs to one <span className={styles.optional}>(optional)</span></span>
                <input type="text" value={course} maxLength={20} placeholder="e.g. CS162" onChange={e => setCourse(e.target.value)} />
              </label>
            </div>
          )}

          {step === 3 && mentor && (
            <div className={o.fieldset}>
              <h1 id="step-title" ref={heading} tabIndex={-1}>What can you help with?</h1>
              <div className={o.field}>
                <label htmlFor="field-help">Things you can help with</label>
                <div className={o.tagBox} data-invalid={!!errors.help}>
                  {help.map(tag => (
                    <span key={tag} className={o.tag}>
                      {tag}
                      <button type="button" aria-label={`Remove ${tag}`} onClick={() => setHelp(help.filter(t => t !== tag))}>×</button>
                    </span>
                  ))}
                  <input id="field-help" type="text" value={draftTag} placeholder={help.length ? "Add another" : "e.g. AVL trees"}
                    onChange={e => setDraftTag(e.target.value)} onKeyDown={onTagKey} onBlur={() => commitDraft()} {...invalid("help")} />
                </div>
                <span className={o.hint}>Topics, skills or course codes: anything a learner might ask about. Press Enter after each one.</span>
                {fieldError("help")}
              </div>
              <div className={o.examples} role="group" aria-label="Add an example">
                {HELP_EXAMPLES.filter(t => !help.some(h => h.toLowerCase() === t.toLowerCase())).map(text => (
                  <button key={text} type="button" onClick={() => setHelp(addTags(help, text))}>+ {text}</button>
                ))}
              </div>
              <label className={o.field}><span>How do you like to help? <span className={styles.optional}>(optional)</span></span>
                <textarea id="field-bio" rows={3} maxLength={BIO_LIMIT} value={bio} onChange={e => setBio(e.target.value)} {...invalid("bio")}
                  placeholder="e.g. I draw it out first, then we code it together. Happy with beginners." />
                {fieldError("bio")}
              </label>
              <label className={o.check}>
                <input type="checkbox" checked={publish} onChange={e => setPublish(e.target.checked)} />
                <span>Let learners find me now. My card says &ldquo;grades not checked yet&rdquo; until the Mentora team checks them.</span>
              </label>
            </div>
          )}

          {step === 4 && (
            <div className={o.fieldset} data-testid="verify-step">
              <h1 id="step-title" ref={heading} tabIndex={-1}>Show how you learned it</h1>
              <p className={o.lead}>Your profile is saved. Learners trust mentors whose grades the Mentora team has checked, and checked mentors show up first. Only the team sees what you send.</p>
              <fieldset className={o.field}>
                <legend>What can you show?</legend>
                <div className={o.choices}>
                  {EVIDENCE_KINDS.map(k => (
                    <label key={k.value} className={`${o.choice} ${o.choiceSmall}`}>
                      <input type="radio" name="kind" value={k.value} checked={kind === k.value} onChange={() => setKind(k.value)} />
                      <strong>{k.label}</strong>
                      <span>{k.hint}</span>
                    </label>
                  ))}
                </div>
              </fieldset>
              <label className={o.field}>Link or description
                <textarea id="field-evidence" rows={3} maxLength={1000} value={evidence} onChange={e => setEvidence(e.target.value)} {...invalid("evidence")}
                  placeholder="e.g. https://drive.google.com/… (transcript, CS162: A, Spring 2026)" />
                <span className={o.hint}>A shared link to a PDF or photo works. Say which course and grade it shows.</span>
                {fieldError("evidence")}
              </label>
            </div>
          )}

          <div className={o.actions}>
            {step === 4 && <button type="button" className={o.back} onClick={() => router.replace(after)} disabled={pending}>Skip for now</button>}
            {step > 1 && step < 4 && <button type="button" className={o.back} onClick={() => { setErrors({}); setStep((step - 1) as Step); }} disabled={pending}>Back</button>}
            <button type="submit" className={styles.primary} disabled={pending}>{step < 3 ? "Continue" : step === 4 ? (pending ? "Sending…" : "Send for checking") : finishLabel}</button>
          </div>
        </form>
      </div>
    </div>
  );
}

"use client";

/**
 * Mentor profile editor (UC-06). Saves stored profile details; every field shown on
 * discovery and the public profile comes from this row, with no client samples.
 */
import { FormEvent, useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { grotesk } from "@/lib/fonts";
import { getMyMentorProfile, saveMyMentorProfile, type MyMentorProfile } from "@/lib/profile-api";
import { isUnauthenticated, loadSession, loginHref, safeNext, type SchoolLevel } from "@/lib/session";

type Draft = {
  headline: string;
  experience: string;
  languages: string;
  bio: string;
  courses: string;
  subjects: string;
  school_level: SchoolLevel;
  teaching_scope: string;
  out_of_scope: string;
  published: boolean;
};

const EMPTY: Draft = {
  headline: "",
  experience: "",
  languages: "",
  bio: "",
  courses: "",
  subjects: "",
  school_level: "university",
  teaching_scope: "",
  out_of_scope: "",
  published: false,
};

const list = (value: string) => [...new Set(value.split(/[,\n]/).map(item => item.trim()).filter(Boolean))];
const lines = (value: string[]) => value.join("\n");

export default function MentorProfilePage() {
  const router = useRouter();
  const [ready, setReady] = useState(false);
  const [draft, setDraft] = useState<Draft>(EMPTY);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    const session = await loadSession();
    if (!session.user) {
      router.replace(loginHref("/profile", session.expired ? "expired" : "signin"));
      return;
    }
    if (session.user.role !== "mentor") {
      router.replace(safeNext("/discover"));
      return;
    }
    const profile: MyMentorProfile = await getMyMentorProfile();
    setDraft({
      headline: profile.headline,
      experience: profile.experience,
      languages: lines(profile.languages),
      bio: profile.bio,
      courses: lines(profile.courses),
      subjects: lines(profile.subjects),
      school_level: (profile.school_level === "high_school" ? "high_school" : "university"),
      teaching_scope: lines(profile.teaching_scope),
      out_of_scope: lines(profile.out_of_scope),
      published: profile.published,
    });
    setReady(true);
  }, [router]);

  useEffect(() => {
    void Promise.resolve().then(load).catch((e: Error) => {
      if (isUnauthenticated(e)) router.replace(loginHref("/profile", "expired"));
      else setError(e.message);
    });
  }, [load, router]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true); setError(""); setStatus("");
    try {
      const saved = await saveMyMentorProfile({
        headline: draft.headline.trim(),
        experience: draft.experience.trim(),
        languages: list(draft.languages),
        bio: draft.bio.trim(),
        courses: list(draft.courses),
        subjects: list(draft.subjects),
        school_level: draft.school_level,
        teaching_scope: list(draft.teaching_scope),
        out_of_scope: list(draft.out_of_scope),
        published: draft.published,
      });
      setDraft(d => ({
        ...d,
        headline: saved.headline,
        experience: saved.experience,
        languages: lines(saved.languages),
        bio: saved.bio,
        courses: lines(saved.courses),
        subjects: lines(saved.subjects),
        teaching_scope: lines(saved.teaching_scope),
        out_of_scope: lines(saved.out_of_scope),
        published: saved.published,
      }));
      setStatus(saved.published ? "Profile saved and published." : "Profile saved as hidden.");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setSaving(false);
    }
  }

  if (!ready) {
    return <div className={`${grotesk.className} mx-auto max-w-3xl px-4 py-10`}><p aria-busy="true">Loading your profile…</p></div>;
  }

  return (
    <div className={`${grotesk.className} mx-auto max-w-3xl px-4 py-10`}>
      <h1 className="text-3xl font-extrabold tracking-[-0.03em]">Your mentor profile</h1>
      <p className="mt-2 text-sm text-slate-600">
        These are the details learners see in discovery and on your public profile.
        Empty fields stay empty; nothing is filled in for you.
      </p>

      <form onSubmit={e => void submit(e)} className="mt-6 space-y-5">
        <label className="block text-sm font-semibold">
          Headline
          <input className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal" maxLength={120}
            value={draft.headline} onChange={e => setDraft({ ...draft, headline: e.target.value })}
            placeholder="Third-year computer science student" />
          <span className="mt-1 block text-xs font-normal text-slate-500">{draft.headline.length}/120</span>
        </label>

        <label className="block text-sm font-semibold">
          Experience, in your own words
          <textarea className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal" rows={5} maxLength={1000}
            value={draft.experience} onChange={e => setDraft({ ...draft, experience: e.target.value })}
            placeholder="Courses you passed, tutoring or TA work, results you are proud of." />
          <span className="mt-1 block text-xs font-normal text-slate-500">{draft.experience.length}/1000</span>
        </label>

        <label className="block text-sm font-semibold">
          Languages you teach in
          <input className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal"
            value={draft.languages} onChange={e => setDraft({ ...draft, languages: e.target.value })}
            placeholder="Vietnamese, English" />
          <span className="mt-1 block text-xs font-normal text-slate-500">Separate with commas or new lines. Maximum 10.</span>
        </label>

        <label className="block text-sm font-semibold">
          Biography
          <textarea className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal" rows={5} maxLength={2000}
            value={draft.bio} onChange={e => setDraft({ ...draft, bio: e.target.value })} />
        </label>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block text-sm font-semibold">
            Courses
            <input className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal"
              value={draft.courses} onChange={e => setDraft({ ...draft, courses: e.target.value })}
              placeholder="CS162, MATH101" />
          </label>
          <label className="block text-sm font-semibold">
            Subjects
            <input className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal"
              value={draft.subjects} onChange={e => setDraft({ ...draft, subjects: e.target.value })}
              placeholder="Computer Science" />
          </label>
        </div>

        <label className="block text-sm font-semibold">
          School level
          <select className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal"
            value={draft.school_level} onChange={e => setDraft({ ...draft, school_level: e.target.value as SchoolLevel })}>
            <option value="university">University</option>
            <option value="high_school">School</option>
          </select>
        </label>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block text-sm font-semibold">
            What you will teach
            <textarea className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal" rows={4}
              value={draft.teaching_scope} onChange={e => setDraft({ ...draft, teaching_scope: e.target.value })}
              placeholder="One scope statement per line" />
          </label>
          <label className="block text-sm font-semibold">
            What is out of scope
            <textarea className="mt-1 w-full rounded border border-slate-300 px-3 py-2 font-normal" rows={4}
              value={draft.out_of_scope} onChange={e => setDraft({ ...draft, out_of_scope: e.target.value })}
              placeholder="One boundary per line" />
          </label>
        </div>

        <label className="flex items-center gap-2 text-sm font-semibold">
          <input type="checkbox" checked={draft.published} onChange={e => setDraft({ ...draft, published: e.target.checked })} />
          Publish my profile in discovery
        </label>

        {error && <p role="alert" className="rounded border border-rose-300 bg-rose-50 p-3 text-sm text-rose-800">{error}</p>}
        {status && <p role="status" className="rounded border border-emerald-300 bg-emerald-50 p-3 text-sm text-emerald-800">{status}</p>}

        <button type="submit" disabled={saving}
          className="rounded border-[1.5px] border-[#18223B] bg-[#FFE45C] px-4 py-2 text-sm font-bold disabled:opacity-50">
          {saving ? "Saving…" : "Save profile"}
        </button>
      </form>
    </div>
  );
}

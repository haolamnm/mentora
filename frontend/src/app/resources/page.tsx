"use client";

/**
 * FG9 / UC-07 course resources (S4-26, S4-34).
 * Learners browse and download active PDFs; mentors upload tagged course
 * material and remove their own files. The server enforces every rule.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import StudySkeleton from "@/components/StudySkeleton";
import { grotesk } from "@/lib/fonts";
import {
  downloadHref,
  listCourses,
  listResources,
  removeResource,
  reportResource,
  uploadResource,
  type Course,
  type Resource,
} from "@/lib/resource-api";
import {
  isUnauthenticated,
  isExpired,
  loadSession,
  loginHref,
  needsOnboarding,
  type SessionUser,
} from "@/lib/session";

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

const date = (value: string) =>
  new Intl.DateTimeFormat("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "Asia/Ho_Chi_Minh",
  }).format(new Date(value));

const size = (bytes: number) =>
  bytes >= 1024 * 1024
    ? `${(bytes / (1024 * 1024)).toFixed(1)} MB`
    : `${Math.max(1, Math.round(bytes / 1024))} KB`;

const STATUS_LABEL: Record<Resource["status"], string> = {
  active: "Published",
  hidden: "Hidden by an administrator",
  removed: "Removed",
};

export default function ResourcesPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [courses, setCourses] = useState<Course[]>([]);
  const [items, setItems] = useState<Resource[]>([]);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [courseCode, setCourseCode] = useState("");
  const [title, setTitle] = useState("");
  const [topic, setTopic] = useState("");
  const [week, setWeek] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const [reporting, setReporting] = useState("");
  const [reportReason, setReportReason] = useState("");

  const toLogin = useCallback(
    (reason?: unknown) => {
      router.replace(loginHref("/resources", isExpired(reason) ? "expired" : "signin"));
    },
    [router],
  );

  const reload = useCallback(
    async (course: string) => {
      setLoading(true);
      setError("");
      try {
        setItems((await listResources(course)).items);
      } catch (reason) {
        if (isUnauthenticated(reason)) {
          toLogin(reason);
          return;
        }
        setError((reason as Error).message);
      } finally {
        setLoading(false);
      }
    },
    [toLogin],
  );

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(
            loginHref("/resources", session.expired ? "expired" : "signin"),
          );
          return;
        }
        if (needsOnboarding(session.user)) {
          router.replace(
            `/onboarding?next=${encodeURIComponent("/resources")}`,
          );
          return;
        }
        setUser(session.user);
        const [catalogue, resources] = await Promise.all([
          listCourses(),
          listResources(),
        ]);
        if (!alive) return;
        setCourses(catalogue.items);
        setItems(resources.items);
        setCourseCode(catalogue.items[0]?.code ?? "");
      } catch (reason) {
        if (!alive) return;
        if (isUnauthenticated(reason)) {
          toLogin(reason);
          return;
        }
        setError((reason as Error).message);
      } finally {
        if (alive) setLoading(false);
      }
    })();
    return () => {
      alive = false;
    };
  }, [router, toLogin]);

  const canUpload = user?.role === "mentor";

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canUpload || !file) return;
    const form = event.currentTarget;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const created = await uploadResource(
        {
          course_code: courseCode,
          title: title.trim(),
          topic: topic.trim(),
          week: week ? Number(week) : null,
        },
        file,
      );
      form.reset();
      setTitle("");
      setTopic("");
      setWeek("");
      setFile(null);
      if (fileInput.current) fileInput.current.value = "";
      setNotice(`Uploaded “${created.filename}”.`);
      await reload(filter);
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function remove(resource: Resource) {
    if (
      !window.confirm(
        `Remove “${resource.title}”? The file stops being downloadable; the record stays for audit.`,
      )
    ) {
      return;
    }
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await removeResource(resource.id);
      setNotice(`Removed “${resource.title}”.`);
      await reload(filter);
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function submitReport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (reportReason.trim().length < 3) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await reportResource(reporting, reportReason.trim());
      setReporting("");
      setReportReason("");
      setNotice("Report submitted for administrator review.");
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip text-[#18223B]`}>
      <div className="max-w-[1060px] mx-auto px-4 sm:px-8 py-9">
        <header className="flex flex-wrap items-end justify-between gap-4 mb-6">
          <div>
            <h1 className="text-3xl sm:text-4xl font-extrabold tracking-[-0.03em] leading-tight">
              Course resources
            </h1>
            <p className="text-sm sm:text-[15px] text-[#5B6680] mt-1.5 max-w-[60ch]">
              Peer-made PDF study material, tagged by course, topic and week.
              Mentors upload; anyone signed in can download.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 min-w-0 max-w-full">
            {user?.role === "admin" && (
              <Link
                href="/admin"
                className={`px-3.5 py-2 text-sm font-bold rounded-[5px] border-[1.5px] border-[#18223B] bg-white transition-colors duration-150 hover:bg-[#EEF1F7] ${focus}`}
              >
                Administrator
              </Link>
            )}
            <label className="text-sm font-semibold min-w-0 max-w-full">
              <span className="sr-only">Filter by course</span>
              <select
                aria-label="Filter by course"
                value={filter}
                onChange={(event) => {
                  setFilter(event.target.value);
                  void reload(event.target.value);
                }}
                className={`max-w-full px-3.5 py-2 rounded-[5px] border-[1.5px] border-[#18223B] bg-white font-semibold ${focus}`}
              >
                <option value="">All courses</option>
                {courses.map((course) => (
                  <option key={course.code} value={course.code}>
                    {course.code.toUpperCase()} — {course.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
        </header>

        <div aria-live="polite" className="space-y-2 mb-5">
          {error && (
            <p role="alert" className="rounded-[4px] border-[1.5px] border-l-[6px] border-[#B8322A] bg-[#FFF5F4] px-4 py-3 text-sm font-semibold text-[#7D1F19]">
              {error}{" "}
              <button className="underline font-bold" onClick={() => void reload(filter)}>
                Try again
              </button>
            </p>
          )}
          {notice && (
            <p role="status" className="rounded-[4px] border-[1.5px] border-l-[6px] border-[#1E6B45] bg-[#E8F4EC] px-4 py-3 text-sm font-semibold text-[#174F34]">
              {notice}
            </p>
          )}
        </div>

        <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px] items-start">
          <section aria-labelledby="resource-list-title" className="min-w-0 order-2 lg:order-1">
            <div className="flex items-center justify-between mb-3">
              <h2 id="resource-list-title" className="text-lg font-extrabold tracking-[-0.015em]">
                {filter ? `${filter.toUpperCase()} resources` : "All resources"}
              </h2>
              <span className="text-xs font-bold text-[#5B6680] tabular-nums">
                {items.length} {items.length === 1 ? "file" : "files"}
              </span>
            </div>

            {loading ? (
              <StudySkeleton rows={3} label="Loading resources…" />
            ) : items.length === 0 ? (
              <div className="rounded-[4px] border-[1.5px] border-dashed border-[#C5CEDF] bg-white p-6 text-sm text-[#5B6680]">
                No resources for this course yet.
                {canUpload ? " Upload the first one." : " A mentor can upload one."}
              </div>
            ) : (
              <ul className="space-y-3">
                {items.map((resource) => {
                  const owner = resource.mentor_id === user?.id;
                  return (
                    <li
                      key={resource.id}
                      data-testid="resource-card"
                      className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-4 transition-colors duration-150 hover:border-[#18223B]"
                    >
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="min-w-0">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="px-2 py-0.5 rounded-[4px] border border-[#18223B] bg-[#FFE45C] text-xs font-bold">
                              {resource.course_code.toUpperCase()}
                            </span>
                            {resource.week !== null && (
                              <span className="text-xs font-semibold text-[#5B6680] tabular-nums">
                                Week {resource.week}
                              </span>
                            )}
                            {resource.status !== "active" && (
                              <span className="px-2 py-0.5 rounded-[4px] border border-[#B8322A] bg-[#FDECEA] text-[#B8322A] text-xs font-bold">
                                {STATUS_LABEL[resource.status]}
                              </span>
                            )}
                          </div>
                          <h3
                            data-testid="resource-title"
                            className="mt-2 font-extrabold text-base tracking-[-0.01em] break-words"
                          >
                            {resource.title}
                          </h3>
                          <p className="text-sm text-[#5B6680] mt-0.5 tabular-nums">
                            {resource.topic || "No topic"} · {size(resource.size_bytes)} ·{" "}
                            {date(resource.created_at)}
                          </p>
                          <p className="text-xs text-[#7A8397] mt-1">
                            {resource.filename}
                            {owner && " · your upload"}
                          </p>
                        </div>
                        <div className="flex flex-wrap items-center gap-2">
                          {resource.status === "active" ? (
                            <>
                              <a
                                href={downloadHref(resource.id, true)}
                                target="_blank"
                                rel="noreferrer"
                                className={`px-3 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#18223B] bg-white transition-colors duration-150 hover:bg-[#EEF1F7] active:translate-y-px ${focus}`}
                              >
                                Preview
                              </a>
                              <a
                                href={downloadHref(resource.id)}
                                className={`px-3 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] text-white transition-colors duration-150 hover:bg-[#1A35A6] active:translate-y-px ${focus}`}
                              >
                                Download
                              </a>
                            </>
                          ) : (
                            <span className="text-xs font-semibold text-[#7A8397]">
                              Not downloadable
                            </span>
                          )}
                          {owner && resource.status !== "removed" && (
                            <button
                              type="button"
                              disabled={busy}
                              onClick={() => void remove(resource)}
                              className={`px-3 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#B8322A] bg-white text-[#B8322A] transition-colors duration-150 hover:bg-[#FDECEA] active:translate-y-px disabled:opacity-50 ${focus}`}
                            >
                              Remove
                            </button>
                          )}
                          {!owner && resource.status === "active" && (
                            <button
                              type="button"
                              onClick={() => {
                                setReporting(resource.id);
                                setReportReason("");
                              }}
                              className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] text-[#5B6680] transition-colors duration-150 hover:bg-[#EEF1F7] hover:text-[#18223B] ${focus}`}
                            >
                              Report
                            </button>
                          )}
                        </div>
                      </div>

                      {reporting === resource.id && (
                        <form onSubmit={(event) => void submitReport(event)} className="mt-3 border-t border-[#DCE2EE] pt-3">
                          <label htmlFor={`report-${resource.id}`} className="block text-sm font-bold mb-1">
                            Why is this file a problem?
                          </label>
                          <textarea
                            id={`report-${resource.id}`}
                            required
                            minLength={3}
                            maxLength={1000}
                            rows={2}
                            value={reportReason}
                            onChange={(event) => setReportReason(event.target.value)}
                            className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                            placeholder="Incorrect answers, unsafe content, not the advertised course…"
                          />
                          <div className="flex gap-2 mt-2">
                            <button
                              type="submit"
                              disabled={busy || reportReason.trim().length < 3}
                              className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] text-white transition-colors duration-150 hover:bg-[#1A35A6] disabled:opacity-50 ${focus}`}
                            >
                              Submit report
                            </button>
                            <button
                              type="button"
                              onClick={() => setReporting("")}
                              className={`px-3.5 py-1.5 text-sm font-semibold rounded-[5px] transition-colors duration-150 hover:bg-[#EEF1F7] ${focus}`}
                            >
                              Cancel
                            </button>
                          </div>
                        </form>
                      )}
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          <aside className="min-w-0 order-1 lg:order-2 lg:sticky lg:top-20">
            {canUpload ? (
              <form
                onSubmit={(event) => void submit(event)}
                className="rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-5 shadow-[6px_6px_0_#2346D5]"
              >
                <h2 className="text-lg font-extrabold tracking-[-0.015em]">Upload a resource</h2>
                <p className="text-xs text-[#5B6680] mt-1 mb-3.5">
                  PDF only, 50 MB maximum. Publish your mentor profile first.
                </p>
                <label htmlFor="resource-course" className="block text-xs font-bold mb-1">
                  Course
                </label>
                <select
                  id="resource-course"
                  required
                  value={courseCode}
                  onChange={(event) => setCourseCode(event.target.value)}
                  className={`w-full mb-3 rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-white px-3 py-2 text-sm ${focus}`}
                >
                  {courses.map((course) => (
                    <option key={course.code} value={course.code}>
                      {course.code.toUpperCase()} — {course.name}
                    </option>
                  ))}
                </select>

                <label htmlFor="resource-title" className="block text-xs font-bold mb-1">
                  Title
                </label>
                <input
                  id="resource-title"
                  required
                  minLength={1}
                  maxLength={200}
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  className={`w-full mb-3 rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                  placeholder="AVL rotations cheat sheet"
                />

                <label htmlFor="resource-topic" className="block text-xs font-bold mb-1">
                  Topic <span className="font-normal text-[#7A8397]">(optional)</span>
                </label>
                <input
                  id="resource-topic"
                  maxLength={200}
                  value={topic}
                  onChange={(event) => setTopic(event.target.value)}
                  className={`w-full mb-3 rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                  placeholder="Rotations"
                />

                <label htmlFor="resource-week" className="block text-xs font-bold mb-1">
                  Week <span className="font-normal text-[#7A8397]">(optional, 1–52)</span>
                </label>
                <input
                  id="resource-week"
                  type="number"
                  min={1}
                  max={52}
                  value={week}
                  onChange={(event) => setWeek(event.target.value)}
                  className={`w-full mb-3 rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                />

                <label htmlFor="resource-file" className="block text-xs font-bold mb-1">
                  PDF file
                </label>
                <input
                  id="resource-file"
                  ref={fileInput}
                  type="file"
                  required
                  accept="application/pdf,.pdf"
                  onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                  className={`w-full mb-4 text-sm ${focus}`}
                />

                <button
                  type="submit"
                  disabled={busy || !file || !courseCode || !title.trim()}
                  className={`w-full px-4 py-2.5 rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] text-white font-bold text-sm transition-colors duration-150 hover:bg-[#1A35A6] active:translate-y-px disabled:opacity-50 ${focus}`}
                >
                  {busy ? "Uploading…" : "Upload resource"}
                </button>
              </form>
            ) : (
              <div className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5 text-sm text-[#5B6680]">
                <h2 className="text-lg font-extrabold tracking-[-0.015em] text-[#18223B]">Sharing material</h2>
                <p className="mt-1.5">
                  Only mentor accounts can upload course resources. You can
                  preview, download and report any published file.
                </p>
                {user && (
                  <p className="mt-3 text-xs">
                    Signed in as <strong className="text-[#18223B]">{user.name}</strong> ({user.role}).
                  </p>
                )}
              </div>
            )}
          </aside>
        </div>
      </div>
    </div>
  );
}

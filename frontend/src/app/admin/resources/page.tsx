"use client";

/**
 * FG9 / UC-07 / UC-11 administrator screens (S4-34, SCRUM-86):
 * reported-resource moderation and course-catalogue editing. Credential review is on
 * /admin; AdminNav switches between them (one queue, not two).
 * The API refuses every action for a non-administrator even if this page is bypassed.
 */
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useState, type FormEvent } from "react";
import AdminNav from "@/components/admin/AdminNav";
import StudySkeleton from "@/components/StudySkeleton";
import { grotesk } from "@/lib/fonts";
import {
  createCourse,
  listCourses,
  listReports,
  listResources,
  moderateResource,
  updateCourse,
  type Course,
  type ModerationAction,
  type Report,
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

type Tab = "reports" | "catalogue";

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

const date = (value: string) =>
  new Intl.DateTimeFormat("en-GB", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Asia/Ho_Chi_Minh",
  }).format(new Date(value));

const STATUS_LABEL: Record<Resource["status"], string> = {
  active: "Published",
  hidden: "Hidden",
  removed: "Removed",
};

export default function AdminResourcesPage() {
  return <Suspense fallback={null}><AdminResources /></Suspense>;
}

function AdminResources() {
  const router = useRouter();
  const params = useSearchParams();
  const tab: Tab = params.get("tab") === "catalogue" ? "catalogue" : "reports";
  const [user, setUser] = useState<SessionUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [reports, setReports] = useState<Report[]>([]);
  const [resources, setResources] = useState<Resource[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [reasons, setReasons] = useState<Record<string, string>>({});

  const [newCourse, setNewCourse] = useState({ code: "", name: "", level: "" });
  const [editing, setEditing] = useState("");

  const loadAll = useCallback(async () => {
    const [openReports, files, catalogue] = await Promise.all([
      listReports("open"),
      listResources(),
      listCourses(),
    ]);
    const sortedReports = [...openReports.items].sort(
      (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    );
    const sortedFiles = [...files.items].sort(
      (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    );
    setReports(sortedReports);
    setResources(sortedFiles);
    setCourses(catalogue.items);
  }, []);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(loginHref("/admin/resources", session.expired ? "expired" : "signin"));
          return;
        }
        if (needsOnboarding(session.user)) {
          router.replace(`/onboarding?next=${encodeURIComponent("/admin/resources")}`);
          return;
        }
        setUser(session.user);
        if (session.user.role === "admin") await loadAll();
      } catch (reason) {
        if (!alive) return;
        if (isUnauthenticated(reason)) {
          router.replace(loginHref("/admin/resources", isExpired(reason) ? "expired" : "signin"));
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
  }, [router, loadAll]);

  const reasonFor = (id: string) => reasons[id]?.trim() ?? "";

  function setReason(id: string, value: string) {
    setReasons((previous) => ({ ...previous, [id]: value }));
  }

  async function run(work: () => Promise<void>, success: string) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await work();
      await loadAll();
      setNotice(success);
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function moderate(
    resource: Pick<Resource, "id">,
    action: ModerationAction,
    reportId?: string,
  ) {
    const key = reportId ?? resource.id;
    const reason = reasonFor(key);
    if (reason.length < 3) return;
    await run(
      async () => {
        await moderateResource(resource.id, action, reason, reportId);
        setReasons((previous) => ({ ...previous, [key]: "" }));
      },
      action === "dismiss"
        ? "Report dismissed; the resource remains available."
        : `Resource ${action === "remove" ? "removed" : action === "hide" ? "hidden" : "restored"}.`,
    );
  }

  async function addCourse(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    await run(async () => {
      await createCourse({
        code: newCourse.code.trim().toLowerCase(),
        name: newCourse.name.trim(),
        level: newCourse.level.trim(),
      });
      form.reset();
      setNewCourse({ code: "", name: "", level: "" });
    }, "Course created.");
  }

  async function saveCourse(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const course = courses.find((item) => item.code === editing);
    if (!course) return;
    await run(async () => {
      await updateCourse(course.code, {
        code: course.code,
        name: course.name,
        level: course.level,
      });
    }, "Course updated.");
  }

  function editCourse(code: string, field: "name" | "level", value: string) {
    setCourses((previous) =>
      previous.map((course) =>
        course.code === code ? { ...course, [field]: value } : course,
      ),
    );
  }

  if (loading) {
    return (
      <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip px-4 sm:px-8 py-9`}>
        <div className="max-w-[1060px] mx-auto">
          <StudySkeleton rows={3} label="Checking administrator access…" />
        </div>
      </div>
    );
  }

  if (!user || user.role !== "admin") {
    return (
      <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip px-4 py-12 text-[#18223B]`}>
        <div className="max-w-[720px] mx-auto rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-6 shadow-[5px_5px_0_#2346D5]">
          <h1 className="text-2xl font-extrabold tracking-[-0.02em]">Administrator only</h1>
          <p className="text-sm text-[#5B6680] mt-2">
            This page moderates course resources and edits the course catalogue. Your
            account does not have the administrator role, and the server would
            refuse these actions regardless of what the browser shows.
          </p>
          {error && (
            <p role="alert" className="mt-3 text-sm font-semibold text-[#B8322A]">
              {error}
            </p>
          )}
        </div>
      </div>
    );
  }

  const openReportCount = reports.length;
  const editingCourse = courses.find((course) => course.code === editing);

  return (
    <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip text-[#18223B]`}>
      <div className="max-w-[1060px] mx-auto px-4 sm:px-8 py-9">
        <AdminNav current={tab} userName={user.name} counts={{ reports: openReportCount, catalogue: courses.length }} />

        <div aria-live="polite" className="space-y-2 mb-5">
          {error && (
            <p role="alert" className="rounded-[4px] border-[1.5px] border-l-[6px] border-[#B8322A] bg-[#FFF5F4] px-4 py-3 text-sm font-semibold text-[#7D1F19]">
              {error}
            </p>
          )}
          {notice && (
            <p role="status" className="rounded-[4px] border-[1.5px] border-l-[6px] border-[#1E6B45] bg-[#E8F4EC] px-4 py-3 text-sm font-semibold text-[#174F34]">
              {notice}
            </p>
          )}
        </div>

        {tab === "reports" && (
          <div className="space-y-8">
            <section aria-label="Open resource reports">
              <h2 className="text-lg font-extrabold tracking-[-0.015em] mb-3">Open reports</h2>
              {reports.length === 0 ? (
                <p className="rounded-[4px] border-[1.5px] border-dashed border-[#C5CEDF] bg-white p-5 text-sm text-[#5B6680]">No open reports.</p>
              ) : (
                <ul className="space-y-3.5">
                  {reports.map((report) => {
                    const resource = resources.find(
                      (item) => item.id === report.resource_id,
                    );
                    return (
                      <li
                        key={report.id}
                        data-testid="report-row"
                        className="rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-5 shadow-[4px_4px_0_#2346D5]"
                      >
                        <div className="flex flex-wrap items-start justify-between gap-2">
                          <div>
                            <h3 className="font-extrabold text-base tracking-[-0.01em]">
                              {resource?.title ?? `Resource ${report.resource_id.slice(0, 8)}`}
                            </h3>
                            <p className="text-xs text-[#5B6680] mt-0.5">
                              Reported by {report.reporter_id} · {date(report.created_at)}
                            </p>
                          </div>
                          <span className="px-2 py-0.5 rounded-[4px] border border-[#B8322A] bg-[#FDECEA] text-[#B8322A] text-xs font-bold">
                            {report.status}
                          </span>
                        </div>
                        <p className="mt-3 border-l-[3px] border-[#FFE45C] bg-[#F7F9FC] px-3 py-2 text-sm">{report.reason}</p>
                        <label htmlFor={`report-reason-${report.id}`} className="block text-xs font-bold mt-3.5 mb-1">
                          Moderation reason
                        </label>
                        <textarea
                          id={`report-reason-${report.id}`}
                          rows={2}
                          value={reasons[report.id] ?? ""}
                          onChange={(event) => setReason(report.id, event.target.value)}
                          className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                          placeholder="Why this decision?"
                        />
                        <div className="flex flex-wrap gap-2 mt-3">
                          <button
                            type="button"
                            disabled={busy || reasonFor(report.id).length < 3}
                            onClick={() => void moderate({ id: report.resource_id }, "dismiss", report.id)}
                            className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#18223B] bg-white text-[#18223B] transition-colors duration-150 hover:bg-[#EEF1F7] disabled:opacity-45 ${focus}`}
                          >
                            Dismiss report
                          </button>
                          {resource && (
                            <>
                              <button
                                type="button"
                                disabled={busy || reasonFor(report.id).length < 3}
                                onClick={() => void moderate(resource, "hide", report.id)}
                                className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] text-white transition-colors duration-150 hover:bg-[#1A35A6] disabled:opacity-45 ${focus}`}
                              >
                                Hide resource
                              </button>
                              <button
                                type="button"
                                disabled={busy || reasonFor(report.id).length < 3}
                                onClick={() => void moderate(resource, "remove", report.id)}
                                className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#B8322A] bg-white text-[#B8322A] transition-colors duration-150 hover:bg-[#FDECEA] disabled:opacity-45 ${focus}`}
                              >
                                Remove resource
                              </button>
                            </>
                          )}
                        </div>
                      </li>
                    );
                  })}
                </ul>
              )}
            </section>

            <section aria-label="All resources">
              <h2 className="text-lg font-extrabold tracking-[-0.015em] mb-3">All resources</h2>
              <ul className="space-y-3.5">
                {resources.map((resource) => {
                  const key = resource.id;
                  return (
                    <li
                      key={resource.id}
                      data-testid="resource-row"
                      className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5 transition-colors duration-150 hover:border-[#18223B]"
                    >
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <h3 className="font-extrabold text-base tracking-[-0.01em]">{resource.title}</h3>
                          <p className="text-xs text-[#5B6680] mt-0.5">
                            {resource.course_code.toUpperCase()} · {resource.mentor_id} ·{" "}
                            {date(resource.created_at)}
                          </p>
                        </div>
                        <span className={`px-2 py-0.5 rounded-[4px] border text-xs font-bold ${
                          resource.status === "active"
                            ? "border-[#1E6B45] bg-[#E3F2E8] text-[#1E6B45]"
                            : resource.status === "hidden"
                              ? "border-[#18223B] bg-[#FFE45C] text-[#18223B]"
                              : "border-[#B8322A] bg-[#FDECEA] text-[#B8322A]"
                        }`}>
                          {STATUS_LABEL[resource.status]}
                        </span>
                      </div>
                      <label htmlFor={`resource-reason-${resource.id}`} className="block text-xs font-bold mt-3.5 mb-1">
                        Moderation reason
                      </label>
                      <textarea
                        id={`resource-reason-${resource.id}`}
                        rows={2}
                        value={reasons[key] ?? ""}
                        onChange={(event) => setReason(key, event.target.value)}
                        className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                        placeholder="Why this decision?"
                      />
                      <div className="flex flex-wrap gap-2 mt-3">
                        {resource.status === "active" && (
                          <button
                            type="button"
                            disabled={busy || reasonFor(key).length < 3}
                            onClick={() => void moderate(resource, "hide")}
                            className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] text-white transition-colors duration-150 hover:bg-[#1A35A6] disabled:opacity-45 ${focus}`}
                          >
                            Hide
                          </button>
                        )}
                        {resource.status !== "active" && (
                          <button
                            type="button"
                            disabled={busy || reasonFor(key).length < 3}
                            onClick={() => void moderate(resource, "restore")}
                            className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#1E6B45] bg-[#1E6B45] text-white transition-colors duration-150 hover:bg-[#175536] disabled:opacity-45 ${focus}`}
                          >
                            Restore resource
                          </button>
                        )}
                        {resource.status !== "removed" && (
                          <button
                            type="button"
                            disabled={busy || reasonFor(key).length < 3}
                            onClick={() => void moderate(resource, "remove")}
                            className={`px-3.5 py-1.5 text-sm font-bold rounded-[5px] border-[1.5px] border-[#B8322A] bg-white text-[#B8322A] transition-colors duration-150 hover:bg-[#FDECEA] disabled:opacity-45 ${focus}`}
                          >
                            Remove
                          </button>
                        )}
                      </div>
                    </li>
                  );
                })}
              </ul>
            </section>
          </div>
        )}

        {tab === "catalogue" && (
          <div className="grid gap-6 lg:grid-cols-2 items-start">
            <form onSubmit={(event) => void addCourse(event)} className="min-w-0 rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-5 shadow-[5px_5px_0_#2346D5]">
              <h2 className="text-lg font-extrabold tracking-[-0.015em]">Add a course</h2>
              <label htmlFor="course-code" className="block text-xs font-bold mt-3.5 mb-1">
                Course code
              </label>
              <input
                id="course-code"
                required
                minLength={2}
                maxLength={20}
                value={newCourse.code}
                onChange={(event) => setNewCourse({ ...newCourse, code: event.target.value })}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                placeholder="cs163"
              />
              <label htmlFor="course-name" className="block text-xs font-bold mt-3.5 mb-1">
                Course name
              </label>
              <input
                id="course-name"
                required
                minLength={2}
                maxLength={160}
                value={newCourse.name}
                onChange={(event) => setNewCourse({ ...newCourse, name: event.target.value })}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                placeholder="Discrete Mathematics"
              />
              <label htmlFor="course-level" className="block text-xs font-bold mt-3.5 mb-1">
                Level <span className="font-normal text-[#7A8397]">(optional)</span>
              </label>
              <input
                id="course-level"
                maxLength={80}
                value={newCourse.level}
                onChange={(event) => setNewCourse({ ...newCourse, level: event.target.value })}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                placeholder="university"
              />
              <button
                type="submit"
                disabled={busy || !newCourse.code.trim() || !newCourse.name.trim()}
                className={`mt-4 px-4 py-2 rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] text-white font-bold text-sm transition-colors duration-150 hover:bg-[#1A35A6] active:translate-y-px disabled:opacity-45 ${focus}`}
              >
                Create course
              </button>
            </form>

            <form onSubmit={(event) => void saveCourse(event)} className="min-w-0 rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5">
              <h2 className="text-lg font-extrabold tracking-[-0.015em]">Edit a course</h2>
              <label htmlFor="edit-course" className="block text-xs font-bold mt-3.5 mb-1">
                Course
              </label>
              <select
                id="edit-course"
                value={editing}
                onChange={(event) => setEditing(event.target.value)}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-white px-3 py-2 text-sm ${focus}`}
              >
                <option value="">Select a course</option>
                {courses.map((course) => (
                  <option key={course.code} value={course.code}>
                    {course.code.toUpperCase()} — {course.name}
                  </option>
                ))}
              </select>

              {editingCourse && (
                <>
                  <p className="mt-3 text-xs text-[#5B6680]">
                    Code <strong className="text-[#18223B]">{editingCourse.code}</strong> is permanent; resources
                    and mentors reference it.
                  </p>
                  <label htmlFor="edit-course-name" className="block text-xs font-bold mt-3.5 mb-1">
                    Course name
                  </label>
                  <input
                    id="edit-course-name"
                    required
                    minLength={2}
                    maxLength={160}
                    value={editingCourse.name}
                    onChange={(event) => editCourse(editingCourse.code, "name", event.target.value)}
                    className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                  />
                  <label htmlFor="edit-course-level" className="block text-xs font-bold mt-3.5 mb-1">
                    Level
                  </label>
                  <input
                    id="edit-course-level"
                    maxLength={80}
                    value={editingCourse.level}
                    onChange={(event) => editCourse(editingCourse.code, "level", event.target.value)}
                    className={`w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm ${focus}`}
                  />
                  <button
                    type="submit"
                    disabled={busy}
                    className={`mt-4 px-4 py-2 rounded-[5px] border-[1.5px] border-[#18223B] bg-[#18223B] text-white font-bold text-sm transition-colors duration-150 hover:bg-[#2A3654] active:translate-y-px disabled:opacity-45 ${focus}`}
                  >
                    Save course
                  </button>
                </>
              )}
            </form>
          </div>
        )}
      </div>
    </div>
  );
}

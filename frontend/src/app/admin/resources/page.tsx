"use client";

/**
 * FG9 / UC-07 / UC-11 administrator screens (S4-34, SCRUM-86):
 * credential review, reported-resource moderation and course-catalogue editing.
 * The API refuses every action for a non-administrator even if this page is bypassed.
 */
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { grotesk } from "@/lib/fonts";
import {
  createCourse,
  decideCredential,
  listCourses,
  listCredentials,
  listReports,
  listResources,
  moderateResource,
  updateCourse,
  type Course,
  type Credential,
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

type Tab = "credentials" | "reports" | "catalogue";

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

export default function AdminPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [tab, setTab] = useState<Tab>("credentials");

  const [credentials, setCredentials] = useState<Credential[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [resources, setResources] = useState<Resource[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [reasons, setReasons] = useState<Record<string, string>>({});

  const [newCourse, setNewCourse] = useState({ code: "", name: "", level: "" });
  const [editing, setEditing] = useState("");

  const loadAll = useCallback(async () => {
    const [queue, openReports, files, catalogue] = await Promise.all([
      listCredentials("pending"),
      listReports("open"),
      listResources(),
      listCourses(),
    ]);
    setCredentials(queue.items);
    setReports(openReports.items);
    setResources(files.items);
    setCourses(catalogue.items);
  }, []);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) {
          router.replace(loginHref("/admin", session.expired ? "expired" : "signin"));
          return;
        }
        if (needsOnboarding(session.user)) {
          router.replace(`/onboarding?next=${encodeURIComponent("/admin")}`);
          return;
        }
        setUser(session.user);
        if (session.user.role === "admin") await loadAll();
      } catch (reason) {
        if (!alive) return;
        if (isUnauthenticated(reason)) {
          router.replace(loginHref("/admin", isExpired(reason) ? "expired" : "signin"));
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

  async function decide(credential: Credential, outcome: "approved" | "rejected") {
    const reason = reasonFor(credential.id);
    if (reason.length < 3) return;
    await run(
      async () => {
        await decideCredential(credential.id, outcome, reason);
        setReasons((previous) => ({ ...previous, [credential.id]: "" }));
      },
      `Credential ${outcome}.`,
    );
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
      <div className={`${grotesk.className} max-w-[1060px] mx-auto px-4 py-10 text-sm text-[#5B6680]`}>
        Checking administrator access…
      </div>
    );
  }

  if (!user || user.role !== "admin") {
    return (
      <div className={`${grotesk.className} max-w-[720px] mx-auto px-4 py-12`}>
        <h1 className="text-2xl font-extrabold">Administrator only</h1>
        <p className="text-sm text-[#5B6680] mt-2">
          This page reviews credentials and moderates course resources. Your
          account does not have the administrator role, and the server would
          refuse these actions regardless of what the browser shows.
        </p>
        {error && (
          <p role="alert" className="mt-3 text-sm text-[#B42318]">
            {error}
          </p>
        )}
      </div>
    );
  }

  const openReportCount = reports.length;
  const pendingCredentials = credentials.length;
  const editingCourse = courses.find((course) => course.code === editing);

  return (
    <div className={`${grotesk.className} min-h-screen bg-[#F7F8FB] text-[#18223B]`}>
      <div className="max-w-[1060px] mx-auto px-4 sm:px-8 py-8">
        <header className="mb-6">
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-[-0.02em]">
            Administration
          </h1>
          <p className="text-sm text-[#5B6680] mt-1">
            Signed in as <strong>{user.name}</strong>. Every decision is recorded
            with your account and a reason.
          </p>
        </header>

        <div aria-live="polite" className="space-y-2 mb-4">
          {error && (
            <p role="alert" className="rounded-[5px] border border-[#B42318] bg-[#FEF3F2] px-3 py-2 text-sm">
              {error}
            </p>
          )}
          {notice && (
            <p role="status" className="rounded-[5px] border border-[#067647] bg-[#ECFDF3] px-3 py-2 text-sm">
              {notice}
            </p>
          )}
        </div>

        <div role="tablist" aria-label="Administration sections" className="flex flex-wrap gap-2 mb-6">
          {(
            [
              ["credentials", `Credentials (${pendingCredentials})`],
              ["reports", `Reports & resources (${openReportCount})`],
              ["catalogue", `Catalogue (${courses.length})`],
            ] as [Tab, string][]
          ).map(([value, label]) => (
            <button
              key={value}
              role="tab"
              aria-selected={tab === value}
              onClick={() => setTab(value)}
              className={`px-4 py-2 text-sm font-semibold rounded-[5px] border-[1.5px] ${
                tab === value
                  ? "bg-[#18223B] text-white border-[#18223B]"
                  : "bg-white border-[#D7DCE7] hover:bg-[#EEF1F7]"
              } ${focus}`}
            >
              {label}
            </button>
          ))}
        </div>

        {tab === "credentials" && (
          <section aria-label="Pending credential claims">
            {credentials.length === 0 ? (
              <p className="text-sm text-[#5B6680]">No pending credential claims.</p>
            ) : (
              <ul className="space-y-3">
                {credentials.map((credential) => (
                  <li
                    key={credential.id}
                    data-testid="credential-row"
                    className="rounded-[8px] border-[1.5px] border-[#D7DCE7] bg-white p-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <h2 className="font-bold">{credential.mentor_name}</h2>
                        <p className="text-sm text-[#5B6680]">
                          {credential.kind} · submitted {date(credential.submitted_at)}
                        </p>
                        {credential.mentor_email && (
                          <p className="text-xs text-[#7A8397]">{credential.mentor_email}</p>
                        )}
                      </div>
                      <span className="px-2 py-0.5 rounded-[4px] bg-[#FFF6E5] text-xs font-bold">
                        {credential.status}
                      </span>
                    </div>
                    <p className="mt-3 rounded-[5px] bg-[#F7F8FB] border border-[#E7EAF1] px-3 py-2 text-sm">
                      {credential.evidence}
                    </p>
                    <label htmlFor={`credential-reason-${credential.id}`} className="block text-sm font-semibold mt-3 mb-1">
                      Review note
                    </label>
                    <textarea
                      id={`credential-reason-${credential.id}`}
                      rows={2}
                      value={reasons[credential.id] ?? ""}
                      onChange={(event) => setReason(credential.id, event.target.value)}
                      className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                      placeholder="What did you check?"
                    />
                    <div className="flex gap-2 mt-2">
                      <button
                        type="button"
                        disabled={busy || reasonFor(credential.id).length < 3}
                        onClick={() => void decide(credential, "approved")}
                        className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] bg-[#067647] text-white disabled:opacity-50 ${focus}`}
                      >
                        Approve
                      </button>
                      <button
                        type="button"
                        disabled={busy || reasonFor(credential.id).length < 3}
                        onClick={() => void decide(credential, "rejected")}
                        className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] border-[1.5px] border-[#B42318] text-[#B42318] disabled:opacity-50 ${focus}`}
                      >
                        Reject
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </section>
        )}

        {tab === "reports" && (
          <div className="space-y-8">
            <section aria-label="Open resource reports">
              <h2 className="text-lg font-bold mb-3">Open reports</h2>
              {reports.length === 0 ? (
                <p className="text-sm text-[#5B6680]">No open reports.</p>
              ) : (
                <ul className="space-y-3">
                  {reports.map((report) => {
                    const resource = resources.find(
                      (item) => item.id === report.resource_id,
                    );
                    return (
                      <li
                        key={report.id}
                        data-testid="report-row"
                        className="rounded-[8px] border-[1.5px] border-[#D7DCE7] bg-white p-4"
                      >
                        <div className="flex flex-wrap items-start justify-between gap-2">
                          <div>
                            <h3 className="font-bold">
                              {resource?.title ?? `Resource ${report.resource_id.slice(0, 8)}`}
                            </h3>
                            <p className="text-xs text-[#7A8397]">
                              Reported by {report.reporter_id} · {date(report.created_at)}
                            </p>
                          </div>
                          <span className="px-2 py-0.5 rounded-[4px] bg-[#FEF3F2] text-[#B42318] text-xs font-bold">
                            {report.status}
                          </span>
                        </div>
                        <p className="mt-2 text-sm">{report.reason}</p>
                        <label htmlFor={`report-reason-${report.id}`} className="block text-sm font-semibold mt-3 mb-1">
                          Moderation reason
                        </label>
                        <textarea
                          id={`report-reason-${report.id}`}
                          rows={2}
                          value={reasons[report.id] ?? ""}
                          onChange={(event) => setReason(report.id, event.target.value)}
                          className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                          placeholder="Why this decision?"
                        />
                        <div className="flex flex-wrap gap-2 mt-2">
                          <button
                            type="button"
                            disabled={busy || reasonFor(report.id).length < 3}
                            onClick={() => void moderate({ id: report.resource_id }, "dismiss", report.id)}
                            className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] border-[1.5px] border-[#667085] text-[#344054] disabled:opacity-50 ${focus}`}
                          >
                            Dismiss report
                          </button>
                          {resource && (
                            <>
                              <button
                                type="button"
                                disabled={busy || reasonFor(report.id).length < 3}
                                onClick={() => void moderate(resource, "hide", report.id)}
                                className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] bg-[#18223B] text-white disabled:opacity-50 ${focus}`}
                              >
                                Hide resource
                              </button>
                              <button
                                type="button"
                                disabled={busy || reasonFor(report.id).length < 3}
                                onClick={() => void moderate(resource, "remove", report.id)}
                                className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] border-[1.5px] border-[#B42318] text-[#B42318] disabled:opacity-50 ${focus}`}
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
              <h2 className="text-lg font-bold mb-3">All resources</h2>
              <ul className="space-y-3">
                {resources.map((resource) => {
                  const key = resource.id;
                  return (
                    <li
                      key={resource.id}
                      data-testid="resource-row"
                      className="rounded-[8px] border-[1.5px] border-[#D7DCE7] bg-white p-4"
                    >
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <h3 className="font-bold">{resource.title}</h3>
                          <p className="text-xs text-[#7A8397]">
                            {resource.course_code.toUpperCase()} · {resource.mentor_id} ·{" "}
                            {date(resource.created_at)}
                          </p>
                        </div>
                        <span className="px-2 py-0.5 rounded-[4px] bg-[#EEF1F7] text-xs font-bold">
                          {STATUS_LABEL[resource.status]}
                        </span>
                      </div>
                      <label htmlFor={`resource-reason-${resource.id}`} className="block text-sm font-semibold mt-3 mb-1">
                        Moderation reason
                      </label>
                      <textarea
                        id={`resource-reason-${resource.id}`}
                        rows={2}
                        value={reasons[key] ?? ""}
                        onChange={(event) => setReason(key, event.target.value)}
                        className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                        placeholder="Why this decision?"
                      />
                      <div className="flex flex-wrap gap-2 mt-2">
                        {resource.status === "active" && (
                          <button
                            type="button"
                            disabled={busy || reasonFor(key).length < 3}
                            onClick={() => void moderate(resource, "hide")}
                            className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] bg-[#18223B] text-white disabled:opacity-50 ${focus}`}
                          >
                            Hide
                          </button>
                        )}
                        {resource.status !== "active" && (
                          <button
                            type="button"
                            disabled={busy || reasonFor(key).length < 3}
                            onClick={() => void moderate(resource, "restore")}
                            className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] bg-[#067647] text-white disabled:opacity-50 ${focus}`}
                          >
                            Restore resource
                          </button>
                        )}
                        {resource.status !== "removed" && (
                          <button
                            type="button"
                            disabled={busy || reasonFor(key).length < 3}
                            onClick={() => void moderate(resource, "remove")}
                            className={`px-3 py-1.5 text-sm font-semibold rounded-[5px] border-[1.5px] border-[#B42318] text-[#B42318] disabled:opacity-50 ${focus}`}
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
          <div className="grid gap-6 lg:grid-cols-2">
            <form onSubmit={(event) => void addCourse(event)} className="rounded-[8px] border-[1.5px] border-[#18223B] bg-white p-4">
              <h2 className="text-lg font-bold">Add a course</h2>
              <label htmlFor="course-code" className="block text-sm font-semibold mt-3 mb-1">
                Course code
              </label>
              <input
                id="course-code"
                required
                minLength={2}
                maxLength={20}
                value={newCourse.code}
                onChange={(event) => setNewCourse({ ...newCourse, code: event.target.value })}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                placeholder="cs163"
              />
              <label htmlFor="course-name" className="block text-sm font-semibold mt-3 mb-1">
                Course name
              </label>
              <input
                id="course-name"
                required
                minLength={2}
                maxLength={160}
                value={newCourse.name}
                onChange={(event) => setNewCourse({ ...newCourse, name: event.target.value })}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                placeholder="Discrete Mathematics"
              />
              <label htmlFor="course-level" className="block text-sm font-semibold mt-3 mb-1">
                Level <span className="font-normal text-[#7A8397]">(optional)</span>
              </label>
              <input
                id="course-level"
                maxLength={80}
                value={newCourse.level}
                onChange={(event) => setNewCourse({ ...newCourse, level: event.target.value })}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                placeholder="university"
              />
              <button
                type="submit"
                disabled={busy || !newCourse.code.trim() || !newCourse.name.trim()}
                className={`mt-4 px-4 py-2 rounded-[5px] bg-[#18223B] text-white font-bold text-sm disabled:opacity-50 ${focus}`}
              >
                Create course
              </button>
            </form>

            <form onSubmit={(event) => void saveCourse(event)} className="rounded-[8px] border-[1.5px] border-[#D7DCE7] bg-white p-4">
              <h2 className="text-lg font-bold">Edit a course</h2>
              <label htmlFor="edit-course" className="block text-sm font-semibold mt-3 mb-1">
                Course
              </label>
              <select
                id="edit-course"
                value={editing}
                onChange={(event) => setEditing(event.target.value)}
                className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] bg-white px-3 py-2 text-sm ${focus}`}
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
                  <p className="mt-3 text-xs text-[#7A8397]">
                    Code <strong>{editingCourse.code}</strong> is permanent; resources
                    and mentors reference it.
                  </p>
                  <label htmlFor="edit-course-name" className="block text-sm font-semibold mt-3 mb-1">
                    Course name
                  </label>
                  <input
                    id="edit-course-name"
                    required
                    minLength={2}
                    maxLength={160}
                    value={editingCourse.name}
                    onChange={(event) => editCourse(editingCourse.code, "name", event.target.value)}
                    className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                  />
                  <label htmlFor="edit-course-level" className="block text-sm font-semibold mt-3 mb-1">
                    Level
                  </label>
                  <input
                    id="edit-course-level"
                    maxLength={80}
                    value={editingCourse.level}
                    onChange={(event) => editCourse(editingCourse.code, "level", event.target.value)}
                    className={`w-full rounded-[5px] border-[1.5px] border-[#C6CDDB] px-3 py-2 text-sm ${focus}`}
                  />
                  <button
                    type="submit"
                    disabled={busy}
                    className={`mt-4 px-4 py-2 rounded-[5px] bg-[#18223B] text-white font-bold text-sm disabled:opacity-50 ${focus}`}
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

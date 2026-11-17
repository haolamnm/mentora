/**
 * FG9 / UC-07 course resources and UC-11 moderation (SCRUM-78, SCRUM-86).
 *
 * The browser never decides who may upload, download or moderate: every call
 * goes through the API and the server re-checks the session role.
 */
import { api, apiUpload } from "./api";

export type Resource = {
  id: string;
  mentor_id: string;
  course_code: string;
  title: string;
  topic: string;
  week: number | null;
  filename: string;
  content_type: string;
  size_bytes: number;
  status: "active" | "hidden" | "removed";
  created_at: string;
};

export type ResourceList = { items: Resource[]; total: number };

export type Course = { code: string; name: string; level: string; created_at: string };
export type CourseList = { items: Course[]; total: number };
export type CourseInput = { code: string; name: string; level: string };

export type Report = {
  id: string;
  resource_id: string;
  reporter_id: string;
  reason: string;
  status: "open" | "dismissed" | "actioned";
  created_at: string;
  resolved_at: string | null;
};
export type ReportQueue = { items: Report[]; total: number };
export type ModerationAction = "dismiss" | "hide" | "restore" | "remove";
export type ModerationResult = {
  resource_id: string;
  action: ModerationAction;
  status: Resource["status"];
  reason: string;
  decided_by: string;
  decided_at: string;
};

export type Credential = {
  id: string;
  mentor_id: string;
  mentor_name: string;
  mentor_email: string | null;
  kind: string;
  evidence: string;
  status: string;
  submitted_at: string;
  credential_status: string;
};
export type CredentialQueue = { items: Credential[]; total: number };
export type CredentialDecision = {
  credential_id: string;
  mentor_id: string;
  outcome: "approved" | "rejected";
  reason: string;
  decided_by: string;
  decided_at: string;
  credential_status: string;
};

export type ResourceUpload = {
  course_code: string;
  title: string;
  topic: string;
  week: number | null;
};

const query = (params: Record<string, string>) => {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value) search.set(key, value);
  const text = search.toString();
  return text ? `?${text}` : "";
};

// The download route is a normal navigation (not JSON), so it stays an <a href>.
export const downloadHref = (id: string, inline = false) =>
  `/api/resources/${id}/download${inline ? "?disposition=inline" : ""}`;

export const listResources = (courseCode = "") =>
  api<ResourceList>(`/resources${query({ course_code: courseCode })}`);

export const uploadResource = (input: ResourceUpload, file: File) => {
  const form = new FormData();
  form.append("course_code", input.course_code);
  form.append("title", input.title);
  form.append("topic", input.topic);
  if (input.week !== null) form.append("week", String(input.week));
  form.append("file", file);
  return apiUpload<Resource>("/resources", form);
};

export const removeResource = (id: string) => api<null>(`/resources/${id}`, "DELETE");

export const reportResource = (id: string, reason: string) =>
  api<Report>(`/resources/${id}/reports`, "POST", { reason });

export const listCourses = () => api<CourseList>("/resources/catalogue");
export const createCourse = (input: CourseInput) =>
  api<Course>("/resources/catalogue", "POST", input);
export const updateCourse = (code: string, input: CourseInput) =>
  api<Course>(`/resources/catalogue/${encodeURIComponent(code)}`, "PUT", input);

export const listReports = (status = "open") =>
  api<ReportQueue>(`/resources/admin/reports${query({ status })}`);

export const moderateResource = (
  id: string,
  action: ModerationAction,
  reason: string,
  reportId?: string,
) =>
  api<ModerationResult>(
    `/resources/${id}/moderation${query({ report_id: reportId ?? "" })}`,
    "POST",
    { action, reason },
  );

export const listCredentials = (status = "pending") =>
  api<CredentialQueue>(`/admin/credentials${query({ status })}`);

export const decideCredential = (
  id: string,
  outcome: CredentialDecision["outcome"],
  reason: string,
) =>
  api<CredentialDecision>(`/admin/credentials/${id}/decision`, "POST", { outcome, reason });

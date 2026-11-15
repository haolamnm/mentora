export type User = { id: string; name: string; role: "learner" | "mentor" };
export type Booking = { id: string; topic: string; status: "confirmed" | "cancelled"; mentor_name: string; learner_name: string };
export type Point = { x: number; y: number };
export type Stroke = { points: Point[] };
export type Whiteboard = { strokes: Stroke[] };
export type Revision = {
  request_id: string; source_version: number; source_sha256: string; provider: string;
  model: string; prompt_version: string; created_at: string;
  content: { summary: string[]; plan: { day: number; task: string }[];
    quiz: { question: string; answer: string; choices: string[]; correct_index: number }[];
    flashcards: { question: string; answer: string; difficulty: string }[] };
};
export type Workspace = {
  id: string; booking_id: string; topic: string; study_brief: string;
  current_version: number; completed_at: string | null; notes: string; whiteboard: Whiteboard;
  consents: Record<string, boolean>; revisions: Revision[]; synchronization: string;
};
export type Mentor = { user_id: string; name: string; bio: string; courses: string[];
  available_slots: number; match: { score: number; label: string; matched_terms: string[];
    signals: { course_points: number; goal_points: number; availability_points: number }; credential_status: string } };

export async function learningApi<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method, credentials: "same-origin", cache: "no-store",
    ...(body === undefined ? {} : { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = data?.detail;
    const message = typeof detail === "string" ? detail : detail?.message ||
      (Array.isArray(detail) ? detail.map((item: { msg: string }) => item.msg).join(" ") : "Service unavailable. Please try again.");
    throw new Error(message);
  }
  return data as T;
}

/**
 * Study room client (S4-23 SCRUM-75, S4-24 SCRUM-76) over the learning API on main:
 * POST /bookings/{id}/workspace, GET/PUT /workspaces/{id}[/notes], /complete,
 * /ai-consent, /revisions. Polling uses GET /workspaces/{id}/sync from SCRUM-67 (#55)
 * when the server has it, and otherwise compares the snapshot's version: either way it
 * is "saved versions + checking every few seconds", never live co-editing.
 */
import { ApiError, api } from "./api";
import type { Revision, Whiteboard } from "./learning-api";

export type {
  BoardBackground,
  Point,
  Revision,
  ShapeElement,
  ShapeKind,
  StickyElement,
  StrokeElement,
  StrokeTool,
  TextElement,
  Whiteboard,
  WhiteboardElement,
} from "./learning-api";

export type Workspace = {
  id: string;
  booking_id: string;
  current_version: number;
  completed_at: string | null;
  created_at: string;
  learner_id: string;
  mentor_id: string;
  booking_status: string;
  topic: string;
  study_brief: string;
  notes: string;
  whiteboard: Whiteboard;
  consents: Record<string, boolean>;
  revisions: Revision[];
  synchronization: string;
};
export type SyncState = { current_version: number; changed: boolean; completed_at: string | null };
export type VersionSummary = {
  version: number;
  author_id: string;
  created_at: string;
  notes_length: number;
  whiteboard_strokes: number;
  whiteboard_elements: number;
  is_current: boolean;
};
export type WorkspaceHistory = { items: VersionSummary[]; current_version: number; total: number };

export const NOTES_LIMIT = 12000;
export const ELEMENT_LIMIT = 200;
export const POINTS_LIMIT = 20000;
export const EMPTY_BOARD: Whiteboard = { version: 2, background: "dots", elements: [] };
export const POLL_MS = 8000;

export const roomHref = (workspaceId: string) => `/study-room?workspace=${encodeURIComponent(workspaceId)}`;
export const wrapUpHref = (workspaceId: string) => `/post-session?workspace=${encodeURIComponent(workspaceId)}`;

/** Opens (or reuses) the private workspace of a confirmed booking. */
export async function openWorkspace(bookingId: string): Promise<string> {
  return (await api<{ id: string }>(`/bookings/${encodeURIComponent(bookingId)}/workspace`, "POST", {})).id;
}

export const getWorkspace = (id: string) => api<Workspace>(`/workspaces/${encodeURIComponent(id)}`);

/** Saved versions, newest first, without note bodies (participants only). */
export const listVersions = (id: string) =>
  api<WorkspaceHistory>(`/workspaces/${encodeURIComponent(id)}/versions`);

export const saveWorkspace = (ws: Workspace, notes: string, whiteboard: Whiteboard) =>
  api<Workspace>(`/workspaces/${encodeURIComponent(ws.id)}/notes`, "PUT", { expected_version: ws.current_version, notes, whiteboard });

export const completeWorkspace = (id: string) => api<Workspace>(`/workspaces/${encodeURIComponent(id)}/complete`, "POST", {});

export const setConsent = (id: string, allowed: boolean) =>
  api<{ consents: Record<string, boolean>; all_consented: boolean }>(`/workspaces/${encodeURIComponent(id)}/ai-consent`, "PUT", { allowed });

/** Every attempt, including a retry after a failure, sends a fresh request ID so a failed one is never replayed. */
export const generateRevision = (ws: Workspace, requestId: string = crypto.randomUUID(), passcode = "") =>
  api<Revision>(`/workspaces/${encodeURIComponent(ws.id)}/revisions`, "POST", { request_id: requestId, source_version: ws.current_version }, passcode ? { "X-Demo-Passcode": passcode } : undefined);

let syncRoute: boolean | null = null; // null = not tried yet

/** Has anyone saved since `since`? Cheap when SCRUM-67's /sync exists, snapshot otherwise. */
export async function checkForChanges(id: string, since: number): Promise<SyncState & { snapshot?: Workspace }> {
  if (syncRoute !== false) {
    try {
      const state = await api<SyncState>(`/workspaces/${encodeURIComponent(id)}/sync?since_version=${since}`);
      syncRoute = true;
      return state;
    } catch (error) {
      // A missing route has no error code; workspace_not_found / cancelled must surface.
      if (!(error instanceof ApiError) || error.code || ![404, 405].includes(error.status)) throw error;
      syncRoute = false;
    }
  }
  const snapshot = await getWorkspace(id);
  return { current_version: snapshot.current_version, changed: snapshot.current_version !== since, completed_at: snapshot.completed_at, snapshot };
}

export const isStale = (error: unknown) => error instanceof ApiError && error.status === 409 && error.code === "stale_notes";

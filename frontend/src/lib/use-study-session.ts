"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { listBookings, type Booking } from "./booking-api";
import { isUnauthenticated, loadSession, loginHref, needsOnboarding, type SessionUser } from "./session";
import { getWorkspace, openWorkspace, type Workspace } from "./workspace-api";

export type StudySession = {
  user: SessionUser | null;
  workspace: Workspace | null;
  booking: Booking | null;
  status: "loading" | "ready" | "error";
  error: string;
};

const VN = { timeZone: "Asia/Ho_Chi_Minh" } as const;
export function sessionWhen(booking: Pick<Booking, "starts_at" | "ends_at"> | null): string {
  if (!booking) return "";
  const start = new Date(booking.starts_at), end = new Date(booking.ends_at);
  const day = start.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", ...VN });
  const t = (d: Date) => d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", ...VN });
  return `${day}, ${t(start)}–${t(end)}`;
}

export function partnerOf(user: SessionUser | null, booking: Booking | null) {
  if (!booking || !user) return { name: "your partner", role: "partner" };
  return user.role === "mentor" ? { name: booking.learner_name, role: "learner" } : { name: booking.mentor_name, role: "mentor" };
}

/**
 * Loads the signed-in user, the workspace from ?workspace= (or opens it from ?booking=),
 * and the booking it belongs to (for names and times, which the snapshot does not carry).
 */
export function useStudySession(path: string) {
  const router = useRouter();
  const [state, setState] = useState<StudySession>({ user: null, workspace: null, booking: null, status: "loading", error: "" });

  const setWorkspace = useCallback((workspace: Workspace) => setState(s => ({ ...s, workspace })), []);

  useEffect(() => {
    let alive = true;
    (async () => {
      const params = new URLSearchParams(location.search);
      try {
        const session = await loadSession();
        if (!alive) return;
        if (!session.user) { router.replace(loginHref(path + location.search, session.expired ? "expired" : "signin")); return; }
        if (needsOnboarding(session.user)) { router.replace(`/onboarding?next=${encodeURIComponent(path + location.search)}`); return; }
        let id = params.get("workspace") || "";
        const bookingId = params.get("booking");
        if (!id && bookingId) {
          id = await openWorkspace(bookingId);
          history.replaceState(null, "", `${path}?workspace=${encodeURIComponent(id)}`);
        }
        if (!id) { router.replace("/learn"); return; }
        const [workspace, bookings] = await Promise.all([getWorkspace(id), listBookings().catch(() => [])]);
        if (!alive) return;
        setState({ user: session.user, workspace, booking: bookings.find(b => b.id === workspace.booking_id) ?? null, status: "ready", error: "" });
      } catch (error) {
        if (!alive) return;
        if (isUnauthenticated(error)) { router.replace(loginHref(path + location.search, "expired")); return; }
        setState(s => ({ ...s, status: "error", error: (error as Error).message }));
      }
    })();
    return () => { alive = false; };
  }, [path, router]);

  return { ...state, setWorkspace };
}

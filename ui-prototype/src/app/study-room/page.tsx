"use client";

import SharedWorkspace, { type WorkspaceMode } from "@/components/workspace/SharedWorkspace";
import { StateSwitcher } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/**
 * UC-04 Conduct Private Study Session.
 * Two-person workspace (WYSIWYG notes + whiteboard) with the Meowtor dock.
 * Video happens in Google Meet; Mentora never records audio/video.
 */
const STATES = ["live", "whiteboard", "refusal", "off-topic", "meet-failed", "disconnected", "reconnected"] as const;

export default function StudyRoomPage() {
  const state = useUiState(STATES, "live") as WorkspaceMode;
  return (
    <>
      <SharedWorkspace mode={state} />
      <StateSwitcher
        current={state}
        states={[
          { id: "live", label: "Main 3–4 · Live notes" },
          { id: "whiteboard", label: "Main 3 · Whiteboard" },
          { id: "refusal", label: "Alt 4a · Answer refused" },
          { id: "off-topic", label: "Alt 4b · Off-topic" },
          { id: "meet-failed", label: "Alt 1a · Meet link failed" },
          { id: "disconnected", label: "Alt · WebSocket lost" },
          { id: "reconnected", label: "Alt · Reconnected + merged" },
        ]}
      />
    </>
  );
}

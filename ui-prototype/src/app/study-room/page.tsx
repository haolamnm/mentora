"use client";

import SharedWorkspace, { type WorkspaceMode } from "@/components/workspace/SharedWorkspace";
import { StateSwitcher } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/**
 * UC-04 Conduct Private Study Session in the Shared Workspace.
 * Two-person workspace (WYSIWYG notes + whiteboard). The mentor teaches; Meowtor is a
 * passive dock that only formats LaTeX/code and captures #flashcard / #quiz tags.
 * There is no video, and nothing is recorded as audio or video (constitution Rule 2.3 / 3.4).
 */
const STATES = ["live", "whiteboard", "refusal", "off-topic", "disconnected", "reconnected", "unauthorized"] as const;

export default function StudyRoomPage() {
  const state = useUiState(STATES, "live") as WorkspaceMode;
  return (
    <>
      <SharedWorkspace mode={state} />
      <StateSwitcher
        current={state}
        states={[
          { id: "live", label: "Main 1–4 · Live notes + dock" },
          { id: "whiteboard", label: "Main 3 · Whiteboard" },
          { id: "refusal", label: "Alt A4 · Solve request refused" },
          { id: "off-topic", label: "Alt · Off-topic policy notice" },
          { id: "disconnected", label: "Alt A1 · WebSocket lost" },
          { id: "reconnected", label: "Alt A1.5 · Back online, synced" },
          { id: "unauthorized", label: "Alt A6 · 403 not a participant" },
        ]}
      />
    </>
  );
}

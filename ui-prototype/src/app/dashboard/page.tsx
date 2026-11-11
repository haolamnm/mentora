"use client";

import Dashboard from "@/components/analytics/Dashboard";
import { StateSwitcher } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/** UC-09 student analytics; `?state=empty` shows alt 1a (no history). */
export default function DashboardPage() {
  const state = useUiState(["main", "empty"] as const, "main");
  return (
    <>
      <Dashboard variant={state} />
      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main · Student analytics" },
          { id: "empty", label: "Alt 1a · No history" },
        ]}
      />
    </>
  );
}

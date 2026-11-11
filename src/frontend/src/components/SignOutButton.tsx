"use client";

import { useState } from "react";
import { useGo } from "@/lib/useGo";
import { Logout } from "reicon-react";

export default function SignOutButton() {
  const [busy, setBusy] = useState(false);
  const go = useGo();

  async function signOut() {
    setBusy(true);
    try {
      await fetch("/api/auth/logout", { method: "POST" });
    } finally {
      go("/login");
    }
  }

  return (
    <button
      type="button"
      onClick={signOut}
      disabled={busy}
      className="px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 text-slate-600 hover:text-slate-900 hover:bg-slate-100 disabled:opacity-60"
    >
      <Logout size={16} />
      {busy ? "Signing out…" : "Sign out"}
    </button>
  );
}

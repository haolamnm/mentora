import type { Metadata } from "next";
import { Verify } from "reicon-react";
import AppShell, { WidgetGrid } from "@/components/AppShell";
import { backendFetch, requireRole } from "@/lib/auth";

export const metadata: Metadata = { title: "Mentor dashboard | Mentora" };

type Dashboard = { greeting: string; verified: boolean; widgets: { title: string; body: string }[] };

export default async function MentorDashboard() {
  const user = await requireRole("mentor", "/mentor");
  const data = (await (await backendFetch("/api/mentor/dashboard")).json()) as Dashboard;

  return (
    <AppShell user={user}>
      <p className="text-xs font-bold uppercase tracking-wider text-amber-700">Mentor dashboard</p>
      <h1 className="mt-1 text-2xl font-black tracking-tight flex items-center gap-2">
        {data.greeting}
        {data.verified && <Verify size={22} className="text-emerald-600" aria-label="Verified" />}
      </h1>
      <p className="text-sm text-slate-500">
        {data.verified
          ? "Your mentor profile is verified."
          : "An admin will review your credentials before your profile is listed."}
      </p>
      <WidgetGrid widgets={data.widgets} />
    </AppShell>
  );
}

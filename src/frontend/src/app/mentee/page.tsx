import type { Metadata } from "next";
import AppShell, { WidgetGrid } from "@/components/AppShell";
import { backendFetch, requireRole } from "@/lib/auth";

export const metadata: Metadata = { title: "Mentee dashboard | Mentora" };

type Dashboard = { greeting: string; school_level: string | null; widgets: { title: string; body: string }[] };

export default async function MenteeDashboard() {
  const user = await requireRole("mentee", "/mentee");
  const data = (await (await backendFetch("/api/mentee/dashboard")).json()) as Dashboard;

  return (
    <AppShell user={user}>
      <p className="text-xs font-bold uppercase tracking-wider text-sky-700">Mentee dashboard</p>
      <h1 className="mt-1 text-2xl font-black tracking-tight">{data.greeting}</h1>
      <p className="text-sm text-slate-500">
        {data.school_level === "high_school" ? "High school learner" : "University learner"} ·
        find a peer mentor and book your first session.
      </p>
      <WidgetGrid widgets={data.widgets} />
    </AppShell>
  );
}

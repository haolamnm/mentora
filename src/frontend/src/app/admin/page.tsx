import type { Metadata } from "next";
import AppShell from "@/components/AppShell";
import { backendFetch, requireRole } from "@/lib/auth";

export const metadata: Metadata = { title: "Admin overview | Mentora" };

type Overview = {
  greeting: string;
  users_by_status: Record<string, number>;
  users_by_role: Record<string, number>;
};

function CountCard({ title, counts }: { title: string; counts: Record<string, number> }) {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
      <h2 className="text-sm font-extrabold">{title}</h2>
      <dl className="mt-3 grid grid-cols-3 gap-3">
        {Object.entries(counts).map(([k, v]) => (
          <div key={k} className="rounded-lg bg-slate-50 border border-slate-100 p-3">
            <dt className="text-[11px] font-bold uppercase text-slate-500">{k}</dt>
            <dd className="text-2xl font-black">{v}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export default async function AdminOverview() {
  const user = await requireRole("admin", "/admin");
  const data = (await (await backendFetch("/api/admin/overview")).json()) as Overview;

  return (
    <AppShell user={user}>
      <p className="text-xs font-bold uppercase tracking-wider text-violet-700">Admin</p>
      <h1 className="mt-1 text-2xl font-black tracking-tight">{data.greeting}</h1>
      <p className="text-sm text-slate-500">Platform accounts at a glance.</p>
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <CountCard title="Accounts by status" counts={data.users_by_status} />
        <CountCard title="Accounts by role" counts={data.users_by_role} />
      </div>
    </AppShell>
  );
}

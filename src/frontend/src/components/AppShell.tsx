import { Brand } from "@/components/Brand";
import SignOutButton from "@/components/SignOutButton";
import type { SessionUser } from "@/lib/auth";
import { roleHome } from "@/lib/routes";

const ROLE_BADGE: Record<string, string> = {
  mentee: "text-sky-800 bg-sky-50 border-sky-300",
  mentor: "text-amber-800 bg-amber-50 border-amber-300",
  admin: "text-violet-800 bg-violet-50 border-violet-300",
};

function initials(name: string) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");
}

export default function AppShell({
  user,
  children,
}: {
  user: SessionUser;
  children: React.ReactNode;
}) {
  const name = user.display_name ?? user.full_name;
  return (
    <div className="flex-1 flex flex-col">
      <header className="sticky top-0 z-50 bg-white border-b border-slate-200 shadow-2xs">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Brand href={roleHome(user.role)} />
          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-slate-900 text-white flex items-center justify-center text-xs font-black">
                {initials(name)}
              </div>
              <div className="leading-tight">
                <p className="text-xs font-extrabold text-slate-900">{name}</p>
                <p className="text-[10px] text-slate-500">{user.email}</p>
              </div>
              <span
                className={`text-[10px] font-bold uppercase px-1.5 py-0.5 rounded border ${ROLE_BADGE[user.role] ?? ""}`}
              >
                {user.role}
              </span>
            </div>
            <SignOutButton />
          </div>
        </div>
      </header>
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-8">{children}</main>
    </div>
  );
}

export function WidgetGrid({ widgets }: { widgets: { title: string; body: string }[] }) {
  return (
    <div className="mt-6 grid gap-4 sm:grid-cols-3">
      {widgets.map((w) => (
        <div key={w.title} className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
          <h2 className="text-sm font-extrabold text-slate-900">{w.title}</h2>
          <p className="mt-1 text-xs text-slate-500">{w.body}</p>
        </div>
      ))}
    </div>
  );
}

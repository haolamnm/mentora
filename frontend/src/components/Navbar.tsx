"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import Image from "next/image";
import { useEffect, useState } from "react";
import { SESSION_EVENT, getSession, signOut, type Role, type SessionUser } from "@/lib/session";
import { grotesk } from "@/lib/fonts";
import { useConnections } from "@/lib/use-connections";

type NavLink = { label: string; href: string; also?: string[] };
const SESSIONS: NavLink = { label: "Sessions", href: "/learn", also: ["/study-room", "/post-session", "/reviews"] };
const LINKS: Record<Role, NavLink[]> = {
  learner: [
    { label: "Feed", href: "/feed" },
    { label: "Find a mentor", href: "/discover" },
    { label: "Network", href: "/connections" },
    { ...SESSIONS, also: [...SESSIONS.also!, "/booking"] },
    { label: "Progress", href: "/progress" },
    { label: "Resources", href: "/resources" },
  ],
  mentor: [
    { label: "Feed", href: "/feed" },
    { label: "Network", href: "/connections" },
    SESSIONS,
    { label: "Open times", href: "/booking" },
    { label: "Profile", href: "/profile" },
    { label: "Progress", href: "/progress", also: ["/credentials"] },
    { label: "Resources", href: "/resources" },
  ],
  admin: [
    { label: "Admin", href: "/admin", also: ["/admin/resources"] },
    { label: "Find a mentor", href: "/discover" },
    { label: "Resources", href: "/resources" },
  ],
};
const isCurrent = (link: NavLink, path: string) => path === link.href || !!link.also?.includes(path) || (link.href === "/discover" && path.startsWith("/mentors/"));

function ConnectedNavbar({ pathname }: { pathname: string }) {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [busy, setBusy] = useState(false);
  // Mentors see how many learners are waiting for an answer, like a network inbox.
  const inbox = useConnections();
  const waiting = inbox.items.filter(c => c.status === "pending").length;
  useEffect(() => {
    let alive = true;
    const refresh = () => { getSession().then(value => { if (alive) setUser(value); }).catch(() => undefined); };
    refresh();
    window.addEventListener(SESSION_EVENT, refresh);
    return () => { alive = false; window.removeEventListener(SESSION_EVENT, refresh); };
  }, [pathname]);
  const authScreen = pathname === "/login" || pathname === "/onboarding";
  async function leave() {
    setBusy(true);
    try { await signOut(); } catch { /* the login page re-checks the session */ }
    setUser(null); setBusy(false);
    router.push("/login");
  }
  const focus = "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";
  return (
    <header className={`border-b-[1.5px] border-[#18223B] bg-white text-[#18223B] ${grotesk.className}`}>
      <nav aria-label="Main navigation" className="max-w-[1240px] mx-auto px-4 sm:px-8 min-h-16 py-2 flex flex-wrap items-center justify-between gap-x-6 gap-y-1">
        <Link href={authScreen || !user ? "/" : user.role === "mentor" ? "/learn" : user.role === "admin" ? "/admin" : "/discover"} className={`flex items-center gap-2 text-[19px] font-extrabold tracking-[-0.03em] rounded ${focus}`}>
          <Image src="/meowtor-avatar.svg" alt="" width={28} height={28} className="rounded-[4px] border border-[#18223B] bg-[#FFE45C]" />
          Mentora
        </Link>
        {!authScreen && (
          <div className="order-3 w-full sm:order-none sm:w-auto flex items-center gap-1 text-sm font-semibold overflow-x-auto">
            {(user ? LINKS[user.role] : []).map(link => {
              const current = isCurrent(link, pathname);
              return (
                <Link key={link.href} href={link.href} aria-current={current ? "page" : undefined}
                  className={`whitespace-nowrap px-3 py-2 rounded-[5px] ${current ? "bg-[#FFE45C] text-[#18223B]" : "text-[#5B6680] hover:text-[#18223B] hover:bg-[#EEF1F7]"} ${focus}`}>
                  {link.label}
                  {link.href === "/connections" && waiting > 0 && (
                    <span data-testid="network-badge" aria-label={`, ${waiting} new request${waiting === 1 ? "" : "s"}`} className="ml-1.5 inline-flex min-w-5 h-5 px-1 items-center justify-center rounded-full bg-[#2346D5] text-white text-[11px] font-bold align-[1px]">{waiting}</span>
                  )}
                </Link>
              );
            })}
          </div>
        )}
        <div className="flex items-center gap-3 text-sm">
          {user ? (
            <>
              <span className="text-[#5B6680] hidden lg:inline max-w-[160px] truncate"><strong className="text-[#18223B] font-semibold">{user.name}</strong></span>
              <button type="button" onClick={() => void leave()} disabled={busy}
                className={`px-3 py-1.5 rounded-[5px] border-[1.5px] border-[#18223B] font-semibold hover:bg-[#EEF1F7] disabled:opacity-50 ${focus}`}>
                {busy ? "Signing out…" : "Sign out"}
              </button>
            </>
          ) : pathname !== "/login" && (
            <Link href={`/login?next=${encodeURIComponent(pathname)}`} className={`px-3 py-1.5 rounded-[5px] border-[1.5px] border-[#18223B] font-semibold ${focus}`}>Sign in</Link>
          )}
        </div>
      </nav>
    </header>
  );
}

export default function Navbar() {
  const pathname = usePathname();
  // The landing page draws its own header.
  // The landing has its own header; the study room is a focus space with its own bar.
  if (pathname === "/" || pathname === "/study-room") return null;
  return <ConnectedNavbar pathname={pathname} />;
}

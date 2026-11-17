"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import Image from "next/image";
import { useEffect, useState } from "react";
import { SESSION_EVENT, getSession, signOut, type SessionUser } from "@/lib/session";
import { grotesk } from "@/lib/fonts";
import {
  Home,
  Cards,
  User,
  Calendar,
  Video,
  Flash,
  Search3,
  MedalStar,
  Star,
} from "reicon-react";

/** Screens backed by the real API use a simple header with the server-reported account. */
const CONNECTED = ["/feed", "/discover", "/connections", "/booking", "/learn", "/study-room", "/post-session", "/reviews", "/progress", "/login", "/onboarding", "/resources", "/admin", "/credentials"];
const isConnected = (path: string) => CONNECTED.includes(path) || path.startsWith("/mentors/") || path.startsWith("/admin/");
const CONNECTED_LINKS = [
  { label: "Feed", href: "/feed" },
  { label: "Find a mentor", href: "/discover" },
  { label: "Connections", href: "/connections" },
  { label: "My sessions", href: "/booking" },
  { label: "Study room", href: "/learn" },
  { label: "Progress", href: "/progress" },
  { label: "Resources", href: "/resources" },
];

function ConnectedNavbar({ pathname }: { pathname: string }) {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [busy, setBusy] = useState(false);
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
      <nav aria-label="Main navigation" className="max-w-[1160px] mx-auto px-4 sm:px-8 min-h-16 py-2 flex flex-wrap items-center justify-between gap-x-6 gap-y-1">
        <Link href={authScreen ? "/login" : "/discover"} className={`flex items-center gap-2 text-[19px] font-extrabold tracking-[-0.03em] rounded ${focus}`}>
          <Image src="/meowtor-avatar.svg" alt="" width={28} height={28} className="rounded-[4px] border border-[#18223B] bg-[#FFE45C]" />
          Mentora
        </Link>
        {!authScreen && (
          <div className="order-3 w-full sm:order-none sm:w-auto flex items-center gap-1 text-sm font-semibold overflow-x-auto">
            {CONNECTED_LINKS.map(link => {
              const current = pathname === link.href || (link.href === "/learn" && (pathname === "/study-room" || pathname === "/post-session"));
              return (
                <Link key={link.href} href={link.href} aria-current={current ? "page" : undefined}
                  className={`whitespace-nowrap px-3 py-2 rounded-[5px] ${current ? "bg-[#FFE45C] text-[#18223B]" : "text-[#5B6680] hover:text-[#18223B] hover:bg-[#EEF1F7]"} ${focus}`}>{link.label}</Link>
              );
            })}
            {user?.role === "admin" && (
              <Link href="/admin" aria-current={pathname === "/admin" ? "page" : undefined}
                className={`whitespace-nowrap px-3 py-2 rounded-[5px] ${pathname === "/admin" ? "bg-[#FFE45C] text-[#18223B]" : "text-[#5B6680] hover:text-[#18223B] hover:bg-[#EEF1F7]"} ${focus}`}>Admin</Link>
            )}
          </div>
        )}
        <div className="flex items-center gap-3 text-sm">
          {user ? (
            <>
              <span className="text-[#5B6680] hidden sm:inline"><strong className="text-[#18223B] font-semibold">{user.name}</strong> <span className="text-xs">({user.role})</span></span>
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
  const [role, setRole] = useState<"Learner" | "Mentor">("Learner");

  const navLinks = [
    { label: "Feed", href: "/", icon: Home },
    { label: "Discover", href: "/discover", icon: Cards },
    { label: "Profile", href: "/profile", icon: User },
    { label: "Calendar", href: "/booking", icon: Calendar },
    { label: "Study Room", href: "/study-room", icon: Video },
    { label: "Flashcards", href: "/post-session", icon: Flash },
  ];

  if (isConnected(pathname)) return <ConnectedNavbar pathname={pathname} />;

  return (
    <header className="sticky top-0 z-50 bg-white border-b border-slate-200 shadow-2xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Brand Logo & Compact Search */}
          <div className="flex items-center gap-4">
            <Link href="/" className="flex items-center gap-2.5 group">
              <div className="relative w-8 h-8 rounded-lg overflow-hidden border border-amber-400 bg-amber-50 flex items-center justify-center flex-shrink-0">
                <Image
                  src="/meowtor-avatar.svg"
                  alt="Meowtor Mascot"
                  width={32}
                  height={32}
                  className="object-cover"
                />
              </div>
              <span className="font-black text-lg tracking-tight text-slate-900 group-hover:text-amber-600 transition-colors">
                Mentora
              </span>
            </Link>

            {/* Social Search Bar - compact & responsive to preserve nav breathing room */}
            <div className="hidden xl:flex items-center relative w-52">
              <span className="absolute left-3 text-slate-400">
                <Search3 size={14} />
              </span>
              <input
                type="text"
                placeholder="Search (CS162)..."
                className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-100 hover:bg-slate-50 focus:bg-white border border-slate-200 rounded-lg text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-1 focus:ring-slate-400 transition-all"
              />
            </div>
          </div>

          {/* Social Navigation Tabs - spacious with generous breathing room */}
          <nav className="flex items-center gap-1.5 md:gap-2">
            {navLinks.map((link) => {
              const isActive = pathname === link.href;
              const IconComponent = link.icon;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`px-3.5 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 transition-all ${
                    isActive
                      ? "bg-slate-900 text-white font-bold shadow-2xs"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/80"
                  }`}
                >
                  <IconComponent size={16} weight={isActive ? "Filled" : "Outline"} />
                  <span className="hidden sm:inline tracking-tight">{link.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* Right Profile & Mode Controls */}
          <div className="flex items-center gap-3">
            {/* Mode Switcher */}
            <button
              onClick={() => setRole(role === "Learner" ? "Mentor" : "Learner")}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-300 transition-colors cursor-pointer"
            >
              <span className="text-amber-600">
                {role === "Learner" ? <Star size={13} weight="Filled" /> : <MedalStar size={13} weight="Filled" />}
              </span>
              <span className="font-bold text-slate-900">{role}</span>
            </button>

            {/* Logged-in User (Anh Tri - Learner) */}
            <Link
              href="/profile"
              className="flex items-center gap-2 pl-2 border-l border-slate-200"
              title="Anh Tri (HCMUS Year 2 CS)"
            >
              <div className="w-8 h-8 rounded-full bg-slate-900 text-white flex items-center justify-center text-xs font-black ring-2 ring-slate-200 hover:ring-amber-400 transition-all">
                AT
              </div>
            </Link>
          </div>

        </div>
      </div>
    </header>
  );
}

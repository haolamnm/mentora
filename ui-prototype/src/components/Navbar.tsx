"use client";

import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import Image from "next/image";
import {
  Home,
  Cards,
  Calendar,
  Notes,
  Flash,
  Search3,
  MedalStar,
  Star,
  ChartBar,
  DocumentUpload,
  ShieldTick,
  Flag,
  UserEdit,
} from "reicon-react";

type NavLink = { label: string; href: string; icon: typeof Home; match?: string };

const learnerLinks: NavLink[] = [
  { label: "Feed", href: "/", icon: Home },
  { label: "Discover", href: "/discover", icon: Cards },
  { label: "Calendar", href: "/booking", icon: Calendar },
  { label: "Study Room", href: "/study-room", icon: Notes, match: "/session" },
  { label: "Flashcards", href: "/post-session", icon: Flash },
  { label: "Progress", href: "/dashboard", icon: ChartBar },
];

const mentorLinks: NavLink[] = [
  { label: "My Profile", href: "/mentor/profile/edit", icon: UserEdit },
  { label: "Resources", href: "/mentor/resources/upload", icon: DocumentUpload },
  { label: "Calendar", href: "/booking", icon: Calendar },
  { label: "Study Room", href: "/study-room", icon: Notes },
  { label: "Analytics", href: "/mentor/analytics", icon: ChartBar },
];

const adminLinks: NavLink[] = [
  { label: "Verification", href: "/admin/verification", icon: ShieldTick },
  { label: "Moderation", href: "/admin/moderation", icon: Flag },
];

/** Routes rendered full-bleed without the app chrome (auth funnel). */
const CHROMELESS = ["/login", "/onboarding"];

export default function Navbar() {
  const pathname = usePathname();
  const params = useSearchParams();
  if (CHROMELESS.includes(pathname)) return null;

  const isAdmin = pathname.startsWith("/admin");
  // Mentor-only screens outside /mentor (e.g. UC-05 wrap-up) opt in with ?as=mentor.
  const mentorState = pathname === "/post-session" && ["wrapup", "mentor-done"].includes(params.get("state") ?? "");
  const isMentor = pathname.startsWith("/mentor") || params.get("as") === "mentor" || mentorState;
  const role = isAdmin ? "Admin" : isMentor ? "Mentor" : "Learner";
  const navLinks = isAdmin ? adminLinks : isMentor ? mentorLinks : learnerLinks;

  const isActive = (link: NavLink) => {
    const base = link.href.split("?")[0];
    if (base === "/") return pathname === "/";
    return pathname === base || pathname.startsWith(base + "/") || (!!link.match && pathname.startsWith(link.match));
  };

  return (
    <>
      <header className="sticky top-0 z-50 bg-white border-b border-slate-200 shadow-2xs">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16 gap-3">
            {/* Brand Logo & Compact Search */}
            <div className="flex items-center gap-4">
              <Link href={isAdmin ? "/admin/verification" : "/"} className="flex items-center gap-2.5 group">
                <div className="relative w-8 h-8 rounded-lg overflow-hidden border border-amber-400 bg-amber-50 flex items-center justify-center flex-shrink-0">
                  <Image src="/meowtor-avatar.svg" alt="" width={32} height={32} className="object-cover" />
                </div>
                <span className="font-black text-lg tracking-tight text-slate-900 group-hover:text-amber-600 transition-colors">
                  Mentora
                </span>
                {isAdmin && (
                  <span className="px-2 py-0.5 rounded-md bg-slate-900 text-white text-[10px] font-bold uppercase tracking-wider">
                    Admin console
                  </span>
                )}
              </Link>

              {!isAdmin && (
                <div className="hidden xl:flex items-center relative w-52">
                  <span className="absolute left-3 text-slate-400">
                    <Search3 size={14} />
                  </span>
                  <input
                    type="text"
                    aria-label="Search courses and mentors"
                    placeholder="Search (CS162)..."
                    className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-100 hover:bg-slate-50 focus:bg-white border border-slate-200 rounded-lg text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-1 focus:ring-slate-400 transition-all"
                  />
                </div>
              )}
            </div>

            {/* Desktop navigation */}
            <nav aria-label="Primary" className="hidden md:flex items-center gap-1 lg:gap-1.5">
              {navLinks.map((link) => {
                const active = isActive(link);
                const IconComponent = link.icon;
                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    aria-current={active ? "page" : undefined}
                    className={`px-3 py-2 rounded-xl text-xs font-semibold flex items-center gap-2 transition-all ${
                      active
                        ? "bg-slate-900 text-white font-bold shadow-2xs"
                        : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/80"
                    }`}
                  >
                    <IconComponent size={16} weight={active ? "Filled" : "Outline"} />
                    <span className="hidden lg:inline tracking-tight">{link.label}</span>
                  </Link>
                );
              })}
            </nav>

            {/* Right Profile & Mode Controls */}
            <div className="flex items-center gap-3">
              <Link
                href={isMentor ? "/" : isAdmin ? "/admin/moderation" : "/mentor/profile/edit"}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-300 transition-colors"
                title="Switch role view"
              >
                <span className="text-amber-600">
                  {role === "Learner" ? <Star size={13} weight="Filled" /> : <MedalStar size={13} weight="Filled" />}
                </span>
                <span className="font-bold text-slate-900">{role}</span>
              </Link>

              <Link href="/profile" className="flex items-center gap-2 pl-2 border-l border-slate-200" title="Profile">
                <div
                  className={`w-8 h-8 rounded-full text-white flex items-center justify-center text-xs font-black ring-2 ring-slate-200 hover:ring-amber-400 transition-all ${
                    isAdmin ? "bg-indigo-700" : isMentor ? "bg-emerald-700" : "bg-slate-900"
                  }`}
                >
                  {isAdmin ? "DN" : isMentor ? "HL" : "AT"}
                </div>
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Mobile bottom navigation (< 768px) */}
      <nav
        aria-label="Primary mobile"
        className="md:hidden fixed bottom-0 inset-x-0 z-50 bg-white border-t border-slate-200 grid"
        style={{ gridTemplateColumns: `repeat(${Math.min(navLinks.length, 5)}, minmax(0, 1fr))` }}
      >
        {navLinks.slice(0, 5).map((link) => {
          const active = isActive(link);
          const IconComponent = link.icon;
          return (
            <Link
              key={link.href}
              href={link.href}
              aria-current={active ? "page" : undefined}
              className={`flex flex-col items-center gap-0.5 py-2 text-[10px] font-bold ${
                active ? "text-slate-900" : "text-slate-500"
              }`}
            >
              <IconComponent size={20} weight={active ? "Filled" : "Outline"} />
              <span>{link.label}</span>
            </Link>
          );
        })}
      </nav>
    </>
  );
}

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import Image from "next/image";
import { useState } from "react";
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

  if (pathname === "/booking" || pathname === "/learn") return (
    <header className="border-b border-slate-200 bg-white">
      <nav aria-label="Main navigation" className="max-w-6xl mx-auto px-5 py-4 flex items-center justify-between gap-4">
        <Link href="/" className="font-bold text-lg text-slate-900">Mentora<span className="text-amber-500">.</span></Link>
        <div className="flex items-center gap-5 text-xs text-slate-600"><Link href="/">UI prototype</Link><Link href="/booking" aria-current={pathname === "/booking" ? "page" : undefined} className="font-bold text-emerald-800">Session booking</Link><Link href="/learn" aria-current={pathname === "/learn" ? "page" : undefined} className="font-bold text-emerald-800">Learning workspace</Link></div>
      </nav>
    </header>
  );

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

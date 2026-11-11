"use client";

import { useState } from "react";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { CloseCircle } from "reicon-react";
import { StudyBoosterBadge } from "@/components/ui/Proto";

/**
 * Floating Meowtor quick dock. It only offers contextual nudges and guiding
 * questions; there is intentionally no free-form "ask anything" input.
 * Hidden where it would distract (auth funnel, admin console) or where the
 * page has its own docked Meowtor panel (study room / archived session).
 */
const HIDDEN_PREFIXES = ["/login", "/onboarding", "/admin", "/study-room", "/session"];

const TIPS: Record<string, string> = {
  "/discover":
    "Nya~ Hao Lam covers 94% of your CS162 syllabus and shares 2 free Saturday slots. What topic do you want to walk into the session already curious about?",
  "/profile":
    "Notice the Mentor Scope box? It says what Hao Lam can and cannot help with, so expectations stay honest from the start.",
  "/booking":
    "Your slot is held for 10 minutes. Before you confirm: which step of the problem do you get stuck on first? Put it in your brief.",
  "/post-session":
    "Try recalling the answer out loud before you flip a card. Then be honest: Hard, Good or Easy?",
  "/review": "Specific feedback helps mentors grow: what did Hao Lam do that made the concept click?",
  "/dashboard": "Your confidence in AVL rotations rose 2 levels this week. Which topic feels shakiest now?",
};

export default function MeowtorCopilot() {
  const [isOpen, setIsOpen] = useState(false);
  const pathname = usePathname();

  if (HIDDEN_PREFIXES.some((p) => pathname.startsWith(p))) return null;

  const tip =
    TIPS[pathname] ??
    (pathname.startsWith("/mentor")
      ? "Tip for mentors: a tight Mentor Scope and a tagged resource library get you verified and booked faster."
      : "Nya! I'm Meowtor. I help you prepare questions before a session and turn your notes into practice afterwards. I never do the homework for you.");

  return (
    <aside aria-label="Meowtor study booster" className="fixed bottom-20 md:bottom-6 right-4 md:right-6 z-40 flex flex-col items-end">
      <div
        className={`mb-3 max-w-xs sm:max-w-sm transition-all duration-200 transform origin-bottom-right ${
          isOpen ? "scale-100 opacity-100" : "scale-95 opacity-0 pointer-events-none"
        }`}
      >
        <div className="bg-[#FFFDF5] border border-amber-300 rounded-xl p-4 shadow-lg text-slate-800 relative">
          <div className="flex items-center justify-between gap-2 pb-2 mb-2 border-b border-amber-200">
            <div className="flex flex-col gap-1">
              <span className="text-xs font-black text-slate-900">Meowtor</span>
              <StudyBoosterBadge />
            </div>
            <button
              onClick={() => setIsOpen(false)}
              className="text-slate-400 hover:text-slate-700 transition-colors"
              aria-label="Close Meowtor tip"
            >
              <CloseCircle size={16} />
            </button>
          </div>
          <p className="text-xs leading-relaxed text-slate-700 font-medium">{tip}</p>
          <div className="absolute -bottom-1.5 right-6 w-3 h-3 bg-[#FFFDF5] border-r border-b border-amber-300 transform rotate-45"></div>
        </div>
      </div>

      <button
        onClick={() => setIsOpen(!isOpen)}
        aria-expanded={isOpen}
        className="flex items-center gap-2 bg-amber-400 hover:bg-amber-300 text-slate-950 font-black text-xs px-3.5 py-2 rounded-full border border-amber-600 shadow-md hover:scale-105 active:scale-95 transition-transform"
      >
        <div className="w-5 h-5 rounded-full overflow-hidden bg-white border border-slate-900 flex-shrink-0">
          <Image src="/meowtor-avatar.svg" alt="" width={20} height={20} className="object-cover" />
        </div>
        <span>Meowtor</span>
        <span className="hidden sm:inline font-semibold text-amber-950/80">· study booster</span>
      </button>
    </aside>
  );
}

"use client";

import { useState } from "react";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { CloseCircle } from "reicon-react";

export default function MeowtorCopilot() {
  const [isOpen, setIsOpen] = useState(false);
  const pathname = usePathname();

  const getContextualTip = () => {
    switch (pathname) {
      case "/profile":
        return "Notice Hao Lam's explicit 'Mentor Scope' box? He clearly outlines what he can teach vs. out-of-scope boundaries to maintain academic integrity.";
      case "/booking":
        return "Slot lock active! Once you click Saturday 14:00, your slot is held for 10 minutes so nobody else can double-book it.";
      case "/study-room":
        return "Privacy Shield Active: 0% server recording. Your voice and video stay 100% private. I only process your written notes when you hit End Session!";
      case "/post-session":
        return "Nya~ I synthesized your AVL rotation notes into 4 active-recall flashcards! Test yourself using the flip card below.";
      default:
        return "Nya! I'm Meowtor 🐱. I evaluate syllabus overlap before sessions and turn your notes into spaced-repetition flashcards after sessions.";
    }
  };

  // Canned prototype copilot: never shown on screens backed by real data (it would misstate facts
  // and its floating panel covers controls on small screens).
  if (["/booking", "/learn", "/discover", "/login", "/onboarding"].includes(pathname)) return null;

  return (
    <aside aria-label="Meowtor AI Copilot" className="fixed bottom-6 right-6 z-50 flex flex-col items-end">
      {/* Speech Bubble */}
      <div
        className={`mb-3 max-w-xs sm:max-w-sm transition-all duration-200 transform origin-bottom-right ${
          isOpen ? "scale-100 opacity-100" : "scale-95 opacity-0 pointer-events-none"
        }`}
      >
        <div className="bg-[#FFFDF5] border border-amber-300 rounded-xl p-4 shadow-lg text-slate-800 relative">
          <div className="flex items-center justify-between pb-2 mb-2 border-b border-amber-200">
            <div className="flex items-center gap-2">
              <span className="text-xs font-black text-slate-900">Meowtor Academic Copilot</span>
              <span className="text-[10px] bg-amber-100 text-amber-900 font-bold px-1.5 py-0.5 rounded border border-amber-300">
                Gemini 4
              </span>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              className="text-slate-400 hover:text-slate-700 transition-colors"
              aria-label="Close copilot message"
            >
              <CloseCircle size={16} />
            </button>
          </div>
          <p className="text-xs leading-relaxed text-slate-700 font-medium">
            {getContextualTip()}
          </p>
          <div className="mt-3 pt-2 border-t border-amber-200 flex items-center justify-between text-[11px] text-amber-900 font-semibold">
            <span>🪙 450 Koban Tokens</span>
            <span className="text-emerald-700">● Zero Egress Fee</span>
          </div>
          <div className="absolute -bottom-1.5 right-6 w-3 h-3 bg-[#FFFDF5] border-r border-b border-amber-300 transform rotate-45"></div>
        </div>
      </div>

      {/* Floating Trigger Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 bg-amber-500 hover:bg-amber-400 text-slate-950 font-black text-xs px-3.5 py-2 rounded-full border border-amber-600 shadow-md hover:scale-105 active:scale-95 transition-transform"
      >
        <div className="w-5 h-5 rounded-full overflow-hidden bg-white border border-slate-900 flex-shrink-0">
          <Image
            src="/meowtor-avatar.svg"
            alt="Meowtor"
            width={20}
            height={20}
            className="object-cover"
          />
        </div>
        <span>Meowtor AI</span>
        <span className="w-1.5 h-1.5 rounded-full bg-emerald-700"></span>
      </button>
    </aside>
  );
}

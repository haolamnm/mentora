"use client";

import Link from "next/link";
import { useState, useEffect, useCallback } from "react";
import Image from "next/image";
import { useRouter } from "next/navigation";
import {
  Cards,
  CloseCircle,
  Heart,
  Calendar,
  Verify,
  Filter,
  Search3,
  SearchStatus,
  Star,
  Refresh,
} from "reicon-react";
import { EmptyState, StateSwitcher, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

function FacetBar({ empty }: { empty: boolean }) {
  const facets = empty
    ? ["Verified only", "Rating ≥ 4.9", "Sun 06:00–08:00", "Grade A+ only"]
    : ["Verified only", "Rating ≥ 4.5", "Weekends"];
  return (
    <div className="mt-4 rounded-2xl bg-white border border-slate-200 p-3 flex flex-col md:flex-row md:items-center gap-3">
      <label className="flex-1 flex items-center gap-2 px-3 py-2 rounded-xl bg-slate-50 border border-slate-300 focus-within:ring-1 focus-within:ring-slate-900">
        <Search3 size={16} className="text-slate-500" />
        <span className="sr-only">Subject, level or course code</span>
        <input
          readOnly
          value={empty ? "Hóa học 10 · Organic nomenclature" : "CS162 · Data Structures"}
          className="flex-1 bg-transparent text-sm font-semibold text-slate-900 focus:outline-none"
        />
        <span className="text-[10px] font-mono text-slate-500">{empty ? "0 results" : "12 results · 84 ms"}</span>
      </label>
      <div className="flex flex-wrap gap-1.5">
        {facets.map((f) => (
          <span key={f} className="px-2.5 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-900 text-[11px] font-bold">
            {f} ✕
          </span>
        ))}
      </div>
    </div>
  );
}

function NoResults() {
  const adjacent = ["Hóa học 11", "Hóa học 10 (any time)", "Organic Chemistry basics", "Sinh học 10"];
  const fallback = [
    { initials: "QA", name: "Quynh Anh", meta: "Hóa học 11 · THPT Lê Hồng Phong", rating: "4.8", slots: "Sat 09:00" },
    { initials: "TK", name: "Tuan Kiet", meta: "Hóa học 10–12 · HCMUS Chemistry Y1", rating: "4.7", slots: "Sun 14:00" },
  ];
  return (
    <div className="mt-6 space-y-5">
      <EmptyState
        withMeowtor
        title="No mentors match all 4 filters"
        body={
          <>
            Nobody teaching <strong>Hóa học 10 · Organic nomenclature</strong> is free on Sunday mornings with a 4.9★
            rating yet. Try loosening a filter, or look at a nearby subject.
          </>
        }
        actions={
          <>
            <button className={btn.primary}><Refresh size={14} /> Clear all filters</button>
            <button className={btn.secondary}>Remove &ldquo;Sun 06:00–08:00&rdquo;</button>
          </>
        }
      />
      <div className="rounded-2xl bg-white border border-slate-200 p-5">
        <div className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
          <SearchStatus size={14} /> Adjacent subjects with open mentors
        </div>
        <div className="flex flex-wrap gap-2">
          {adjacent.map((a) => (
            <button key={a} className="px-3 py-1.5 rounded-full bg-amber-50 hover:bg-amber-100 border border-amber-300 text-amber-950 text-xs font-bold cursor-pointer">
              {a} →
            </button>
          ))}
        </div>
        <div className="mt-5 text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">Unfiltered mentors for Hóa học</div>
        <div className="grid sm:grid-cols-2 gap-3">
          {fallback.map((m) => (
            <div key={m.name} className="flex items-center gap-3 p-3 rounded-xl border border-slate-200 bg-slate-50">
              <span className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center text-sm font-black">{m.initials}</span>
              <div className="flex-1 min-w-0">
                <div className="text-sm font-bold text-slate-900">{m.name}</div>
                <div className="text-[11px] text-slate-500 truncate">{m.meta}</div>
                <div className="text-[11px] text-slate-700 flex items-center gap-1 mt-0.5">
                  <Star size={11} weight="Filled" className="text-amber-500" /> {m.rating} · next free {m.slots}
                </div>
              </div>
              <Link href="/profile" className={btn.secondary}>View</Link>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default function DiscoverPage() {
  const router = useRouter();
  const state = useUiState(["main", "empty"] as const, "main");
  const [currentCard, setCurrentCard] = useState(0);
  const [savedMentors, setSavedMentors] = useState<number[]>([]);
  const [selectedFilter, setSelectedFilter] = useState("All");

  const mentors = [
    {
      id: 1,
      name: "Hao Lam",
      initials: "HL",
      university: "HCMUS (VNU-HCM)",
      major: "Computer Science (Year 3)",
      gpa: "3.82 / 4.0",
      gradeProof: "CS162: Grade 9.8/10 (A+)",
      matchScore: 94,
      matchBreakdown: { syllabus: 98, schedule: 92, style: 95 },
      targetCourse: "CS162: Data Structures",
      strengths: ["AVL Trees & Rotations", "Graph Traversals (BFS/DFS)", "Complexity O(n) Proofs"],
      schedule: "Saturday 14:00 - 18:00 (Matches your slot!)",
      teachingStyle: "Socratic questioning & interactive C++ live-coding",
      rate: "0 VND (Peer Exchange) or 50k VND / hr",
      badges: ["Fast Responder (<15m)", "Top 5% Algorithm Mentor", "Verified Transcript"],
      aiQuote: "Hao solved AVL rebalancing in his midterm and has 2 open slots this Saturday!",
    },
    {
      id: 2,
      name: "Minh Anh Le",
      initials: "MA",
      university: "FTU (Foreign Trade Univ)",
      major: "International Economics (Year 4)",
      gpa: "3.89 / 4.0",
      gradeProof: "Calculus II: 9.5/10 (A+)",
      matchScore: 88,
      matchBreakdown: { syllabus: 85, schedule: 95, style: 89 },
      targetCourse: "MTH251: Discrete Math",
      strengths: ["Logic & Proofs", "Combinatorics", "Exam Strategy"],
      schedule: "Sunday 09:00 - 12:00",
      teachingStyle: "Structured step-by-step walk-throughs & past-paper drills",
      rate: "80,000 VND / hr",
      badges: ["Dean's List 2025", "40+ Mentored Scholars"],
      aiQuote: "Highly rated for patient explanations of mathematical induction!",
    },
    {
      id: 3,
      name: "Duc Nguyen",
      initials: "DN",
      university: "HCMUT (Bach Khoa)",
      major: "Software Engineering (Year 3)",
      gpa: "3.75 / 4.0",
      gradeProof: "OOP & Systems: 9.0/10",
      matchScore: 82,
      matchBreakdown: { syllabus: 80, schedule: 84, style: 85 },
      targetCourse: "CS201: Object-Oriented Dev",
      strengths: ["Design Patterns", "Memory Safety", "Modern C++ & Rust"],
      schedule: "Weekday evenings (20:00 - 22:00)",
      teachingStyle: "Hands-on code reviews & real-world debugging",
      rate: "0 VND (Peer Credit)",
      badges: ["FAANG Intern Finalist", "Linux Kernel Contributor"],
      aiQuote: "Excellent for hands-on project architecture and clean coding practices!",
    },
  ];

  // Dynamic Filtering based on selected pill
  const filteredMentors = mentors.filter((m) => {
    if (selectedFilter === "All") return true;
    if (selectedFilter === "CS162") return m.targetCourse.includes("CS162");
    if (selectedFilter === "MTH251") return m.targetCourse.includes("MTH251");
    if (selectedFilter === "CS201") return m.targetCourse.includes("CS201");
    if (selectedFilter === "Weekends") {
      const s = m.schedule.toLowerCase();
      return s.includes("saturday") || s.includes("sunday");
    }
    return true;
  });

  const activeIndex = Math.min(currentCard, Math.max(0, filteredMentors.length - 1));
  const currentMentor = filteredMentors[activeIndex] || mentors[0];

  const handlePass = useCallback(() => {
    if (filteredMentors.length <= 1) return;
    setCurrentCard((prev) => (prev < filteredMentors.length - 1 ? prev + 1 : 0));
  }, [filteredMentors.length]);

  const handleSave = useCallback(() => {
    if (!currentMentor) return;
    if (!savedMentors.includes(currentMentor.id)) {
      setSavedMentors((prev) => [...prev, currentMentor.id]);
    }
    handlePass();
  }, [currentMentor, savedMentors, handlePass]);

  // Keyboard navigation: ArrowLeft (Pass), ArrowRight (Save), Space (Book)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;

      if (e.key === "ArrowLeft") {
        e.preventDefault();
        handlePass();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        handleSave();
      } else if (e.code === "Space") {
        e.preventDefault();
        router.push("/booking");
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [handlePass, handleSave, router]);

  const handleFilterChange = (filter: string) => {
    setSelectedFilter(filter);
    setCurrentCard(0);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        
        {/* Top Header & Filter Chips */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <Cards size={20} className="text-amber-600" weight="Filled" />
              <h1 className="text-xl font-black text-slate-900">Mentor Compatibility Match Cards</h1>
              <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 text-xs font-bold border border-amber-300">
                Tinder-Style
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Swipe or use keyboard arrows to evaluate peer mentors based on syllabus overlap and schedule fit.
            </p>
          </div>

          {/* Clean Flat Filter Pills */}
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 sm:pb-0">
            <span className="text-slate-400 mr-0.5 hidden sm:inline">
              <Filter size={14} />
            </span>
            {["All", "CS162", "MTH251", "CS201", "Weekends"].map((filter) => (
              <button
                key={filter}
                onClick={() => handleFilterChange(filter)}
                className={`px-3 py-1 rounded-lg text-xs font-bold transition-colors ${
                  selectedFilter === filter
                    ? "bg-slate-900 text-white"
                    : "bg-white text-slate-700 hover:bg-slate-100 border border-slate-200"
                }`}
              >
                {filter}
              </button>
            ))}
          </div>
        </div>

        {/* UC-02 step 1–2: subject / course search + facets */}
        <FacetBar empty={state === "empty"} />

        {state === "empty" ? (
          <NoResults />
        ) : (
        /* Card Arena */
        <div className="mt-6 flex justify-center">
          <div className="w-full max-w-xl">
            
            {/* Flat Social Match Card */}
            <div className="bg-white border-2 border-slate-200 rounded-2xl shadow-sm overflow-hidden">
              
              {/* Meowtor Solid Amber Bar */}
              <div className="bg-amber-400 border-b border-amber-500 px-5 py-3 text-slate-950 flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <div className="w-7 h-7 rounded-lg overflow-hidden bg-white border border-slate-900 flex-shrink-0">
                    <Image
                      src="/meowtor-avatar.svg"
                      alt="Meowtor"
                      width={28}
                      height={28}
                      className="object-cover"
                    />
                  </div>
                  <div>
                    <div className="text-[10px] uppercase font-black tracking-wider text-slate-950">
                      Mutual Compatibility
                    </div>
                    <div className="text-xs font-bold text-slate-900 line-clamp-1">
                      {currentMentor.aiQuote}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-2xl font-black tracking-tight leading-none text-slate-950">
                    {currentMentor.matchScore}%
                  </div>
                  <div className="text-[9px] font-bold uppercase tracking-wide text-slate-900">
                    Fit Score
                  </div>
                </div>
              </div>

              {/* Card Body */}
              <div className="p-6">
                
                {/* Mentor Identity */}
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-center gap-3.5">
                    <div className="w-14 h-14 rounded-xl bg-slate-900 text-white flex items-center justify-center text-lg font-black border border-slate-300">
                      {currentMentor.initials}
                    </div>
                    <div>
                      <div className="flex items-center gap-1.5">
                        <h2 className="text-lg font-black text-slate-900">{currentMentor.name}</h2>
                        <Verify size={15} className="text-emerald-700" weight="Filled" />
                      </div>
                      <p className="text-xs text-slate-600 font-medium">{currentMentor.major}</p>
                      <p className="text-xs text-slate-900 font-bold">{currentMentor.university}</p>
                    </div>
                  </div>

                  <div className="text-right">
                    <span className="inline-block px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-bold">
                      GPA {currentMentor.gpa}
                    </span>
                    <div className="text-[11px] text-slate-500 font-medium mt-1">{currentMentor.gradeProof}</div>
                  </div>
                </div>

                {/* Compatibility Breakdown Bars */}
                <div className="mt-5 p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                  <div className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-2">
                    Meowtor Match Breakdown
                  </div>
                  <div className="grid grid-cols-3 gap-3 text-center">
                    <div>
                      <div className="text-xs font-bold text-slate-900">{currentMentor.matchBreakdown.syllabus}%</div>
                      <div className="text-[10px] text-slate-500 font-medium">Syllabus Match</div>
                      <div className="w-full bg-slate-200 h-1.5 rounded-full mt-1 overflow-hidden">
                        <div className="bg-amber-500 h-full rounded-full" style={{ width: `${currentMentor.matchBreakdown.syllabus}%` }}></div>
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-bold text-slate-900">{currentMentor.matchBreakdown.schedule}%</div>
                      <div className="text-[10px] text-slate-500 font-medium">Schedule Overlap</div>
                      <div className="w-full bg-slate-200 h-1.5 rounded-full mt-1 overflow-hidden">
                        <div className="bg-emerald-600 h-full rounded-full" style={{ width: `${currentMentor.matchBreakdown.schedule}%` }}></div>
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-bold text-slate-900">{currentMentor.matchBreakdown.style}%</div>
                      <div className="text-[10px] text-slate-500 font-medium">Learning Style</div>
                      <div className="w-full bg-slate-200 h-1.5 rounded-full mt-1 overflow-hidden">
                        <div className="bg-indigo-700 h-full rounded-full" style={{ width: `${currentMentor.matchBreakdown.style}%` }}></div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Details Section */}
                <div className="mt-4 space-y-2.5 text-xs">
                  <div>
                    <span className="text-slate-500 font-medium">Teaching Focus: </span>
                    <span className="text-slate-900 font-bold">{currentMentor.targetCourse}</span>
                  </div>

                  <div>
                    <span className="text-slate-500 font-medium">Core Strengths: </span>
                    <div className="flex flex-wrap gap-1 mt-1">
                      {currentMentor.strengths.map((s, idx) => (
                        <span key={idx} className="px-2 py-0.5 rounded bg-slate-100 text-slate-800 border border-slate-200 font-mono text-[11px]">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div>
                    <span className="text-slate-500 font-medium">Free Slot: </span>
                    <span className="text-emerald-700 font-bold">{currentMentor.schedule}</span>
                  </div>

                  <div>
                    <span className="text-slate-500 font-medium">Pedagogy Style: </span>
                    <span className="text-slate-700 italic">{currentMentor.teachingStyle}</span>
                  </div>

                  <div className="pt-2 flex items-center justify-between border-t border-slate-100">
                    <div>
                      <span className="text-slate-500">Rate: </span>
                      <span className="text-slate-900 font-extrabold">{currentMentor.rate}</span>
                    </div>
                    <div className="flex gap-1">
                      {currentMentor.badges.map((b, i) => (
                        <span key={i} className="text-[10px] px-2 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
                          {b}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Flat Action Buttons */}
                <div className="mt-6 grid grid-cols-3 gap-3">
                  <button
                    onClick={handlePass}
                    className="py-2.5 rounded-xl bg-white hover:bg-rose-50 text-rose-700 font-bold text-xs border border-slate-300 hover:border-rose-400 transition-colors flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <CloseCircle size={15} />
                    <span>Pass</span>
                  </button>

                  <button
                    onClick={handleSave}
                    className="py-2.5 rounded-xl bg-white hover:bg-pink-50 text-pink-700 font-bold text-xs border border-slate-300 hover:border-pink-400 transition-colors flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <Heart size={15} weight={savedMentors.includes(currentMentor.id) ? "Filled" : "Outline"} />
                    <span>{savedMentors.includes(currentMentor.id) ? "Saved" : "Shortlist"}</span>
                  </button>

                  <Link
                    href="/booking"
                    className="py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs border border-slate-900 transition-colors flex items-center justify-center gap-1.5"
                  >
                    <Calendar size={15} />
                    <span>Schedule</span>
                  </Link>
                </div>

                {/* View Full Profile Link */}
                <div className="mt-4 text-center">
                  <Link
                    href="/profile"
                    className="text-xs text-indigo-700 hover:underline font-semibold"
                  >
                    View {currentMentor.name}&apos;s Full LinkedIn-Style Scope &amp; Transcript Proofs →
                  </Link>
                </div>

              </div>

              {/* Card Counter Footer */}
              <div className="bg-slate-50 px-6 py-2.5 border-t border-slate-200 flex items-center justify-between text-[11px] text-slate-500 font-medium">
                <span>Card {activeIndex + 1} of {filteredMentors.length}</span>
                <span>Keyboard: ← (Pass) | → (Save) | Space (Book)</span>
              </div>

            </div>

            {/* Saved Shortlist Drawer */}
            {savedMentors.length > 0 && (
              <div className="mt-4 p-4 rounded-xl bg-white border border-slate-200 shadow-2xs">
                <div className="text-xs font-bold text-pink-700 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                  <Heart size={14} weight="Filled" />
                  <span>Shortlisted Mentors ({savedMentors.length})</span>
                </div>
                <div className="flex flex-wrap gap-2">
                  {savedMentors.map((id) => {
                    const m = mentors.find((x) => x.id === id);
                    if (!m) return null;
                    return (
                      <Link
                        key={id}
                        href="/booking"
                        className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-50 hover:bg-slate-100 text-xs font-semibold text-slate-900 border border-slate-200"
                      >
                        <span className="w-5 h-5 rounded bg-slate-900 text-white flex items-center justify-center text-[10px] font-bold">
                          {m.initials}
                        </span>
                        <span>{m.name}</span>
                        <span className="text-amber-800 text-[10px] font-bold">({m.matchScore}%)</span>
                      </Link>
                    );
                  })}
                </div>
              </div>
            )}

          </div>
        </div>
        )}

      </div>
      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main · Match cards" },
          { id: "empty", label: "Alt 3a · No results" },
        ]}
      />
    </div>
  );
}

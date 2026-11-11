"use client";

import Link from "next/link";
import { useState, useEffect } from "react";
import Image from "next/image";
import {
  ArrowLeft,
  Calendar,
  Clock,
  ShieldTick,
  Verify,
  Star,
  Document,
} from "reicon-react";
import { StateSwitcher } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";
import { BookingConfirmed, BriefFallback, BriefIntake, ConflictModal } from "./BookingStates";

const STATES = ["main", "brief-intake", "ai-limited", "conflict", "confirmed"] as const;

export default function BookingPage() {
  const state = useUiState(STATES, "main");
  const [selectedSlot, setSelectedSlot] = useState<string>("Sat-14");
  const [lockSeconds, setLockSeconds] = useState(600); // 10 minutes lock
  const [topic, setTopic] = useState("AVL Tree Left-Right Rotations & Midterm Prep");
  const [briefNotes, setBriefNotes] = useState("Need help understanding when to use double rotation vs single rotation for CS162 midterm.");

  // Countdown timer simulation for conflict-free slot lock
  useEffect(() => {
    const timer = setInterval(() => {
      setLockSeconds((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const formatTime = (secs: number) => {
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
  };

  const timeSlots = [
    { time: "08:00 - 09:00", mon: "Busy", tue: "Busy", wed: "Open", thu: "Busy", fri: "Open", sat: "Busy" },
    { time: "14:00 - 15:00", mon: "Open", tue: "Busy", wed: "Open", thu: "Open", fri: "Busy", sat: "Sat-14" },
    { time: "19:00 - 20:00", mon: "Open", tue: "Open", wed: "Open", thu: "Open", fri: "Open", sat: "Open" },
    { time: "20:30 - 21:30", mon: "Busy", tue: "Open", wed: "Busy", thu: "Open", fri: "Busy", sat: "Sat-20" },
  ];

  const switcher = (
    <StateSwitcher
      current={state}
      states={[
        { id: "main", label: "Main · Slot + brief" },
        { id: "brief-intake", label: "Alt 3b · Brief intake" },
        { id: "ai-limited", label: "Alt · Meowtor 429" },
        { id: "conflict", label: "Alt 3a · 409 slot taken" },
        { id: "confirmed", label: "Main 5 · Confirmed" },
      ]}
    />
  );

  if (state === "confirmed") {
    return (
      <>
        <BookingConfirmed />
        {switcher}
      </>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 py-6 px-4 sm:px-6 lg:px-8">
      {state === "conflict" && <ConflictModal />}
      {switcher}
      <div className="max-w-5xl mx-auto">
        
        {/* Navigation Breadcrumb */}
        <div className="mb-4 flex items-center justify-between">
          <Link
            href="/profile"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition-colors"
          >
            <ArrowLeft size={14} />
            <span>Back to Hao Lam&apos;s Profile</span>
          </Link>
          <div className="flex items-center gap-2">
            <span className="text-xs px-2.5 py-0.5 rounded bg-white text-slate-700 border border-slate-200 font-medium">
              Duration: 60 mins
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Left Column (2 Cols): Calendar Matrix & Study Brief */}
          <div className="lg:col-span-2 space-y-5">
            
            {/* Step 1: Calendar Matrix Card */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
                <div>
                  <div className="flex items-center gap-2">
                    <Calendar size={16} className="text-amber-600" />
                    <h2 className="text-sm font-extrabold text-slate-900">1. Select Available Time Slot</h2>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5 font-medium">Week of Oct 19 - Oct 25, 2026 (Real-time synchronization)</p>
                </div>
                
                {/* Hold Lock Timer Badge */}
                <div className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-amber-50 border border-amber-300 text-amber-900 text-xs font-bold">
                  <Clock size={13} className="text-amber-600" />
                  <span>Locked: {formatTime(lockSeconds)}</span>
                </div>
              </div>

              {/* Weekly Slot Grid */}
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-center border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-600">
                      <th className="py-2.5 px-2 text-left font-bold">Time</th>
                      <th className="py-2.5 px-2 font-bold">Mon 19</th>
                      <th className="py-2.5 px-2 font-bold">Tue 20</th>
                      <th className="py-2.5 px-2 font-bold">Wed 21</th>
                      <th className="py-2.5 px-2 font-bold">Thu 22</th>
                      <th className="py-2.5 px-2 font-bold">Fri 23</th>
                      <th className="py-2.5 px-2 font-bold text-amber-900 bg-amber-50 rounded-t">Sat 24</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {timeSlots.map((row, idx) => (
                      <tr key={idx} className="hover:bg-slate-50 transition-colors">
                        <td className="py-2.5 px-2 text-left font-mono text-[11px] text-slate-600 font-medium">{row.time}</td>
                        {["mon", "tue", "wed", "thu", "fri", "sat"].map((day) => {
                          const val = row[day as keyof typeof row];
                          const isBusy = val === "Busy";
                          const isSelected = selectedSlot === val;
                          const isMatchSlot = val === "Sat-14";

                          return (
                            <td key={day} className="py-1.5 px-1">
                              {isBusy ? (
                                <span className="inline-block px-2 py-1 rounded text-[10px] text-slate-400 bg-slate-100 cursor-not-allowed">
                                  Busy
                                </span>
                              ) : (
                                <button
                                  onClick={() => setSelectedSlot(val)}
                                  className={`w-full py-1.5 px-2 rounded-lg font-bold text-[11px] transition-colors cursor-pointer ${
                                    isSelected
                                      ? "bg-slate-900 text-white font-extrabold"
                                      : isMatchSlot
                                      ? "bg-amber-100 hover:bg-amber-200 text-amber-900 border border-amber-300 font-bold"
                                      : "bg-white hover:bg-slate-100 text-slate-700 border border-slate-200"
                                  }`}
                                >
                                  {isMatchSlot ? "Match" : "Open"}
                                </button>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="mt-3 pt-3 border-t border-slate-100 text-[11px] text-slate-500 flex items-center justify-between">
                <span>Highlighted slot matches your weekend availability profile.</span>
                <span className="text-emerald-700 font-bold flex items-center gap-1">
                  <ShieldTick size={13} weight="Filled" />
                  <span>10-Minute Lock Hold Active</span>
                </span>
              </div>
            </div>

            {/* Step 2: Mentee Study Brief with Meowtor AI */}
            {state === "brief-intake" ? (
              <BriefIntake />
            ) : state === "ai-limited" ? (
              <BriefFallback />
            ) : (
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <Document size={16} className="text-amber-600" />
                  <h2 className="text-sm font-extrabold text-slate-900">2. Mentee Study Brief (Meowtor AI Assisted)</h2>
                </div>
                <span className="text-[10px] bg-slate-100 text-slate-700 px-2 py-0.5 rounded border border-slate-200 font-bold">
                  Pre-Session Prep
                </span>
              </div>

              {/* Meowtor AI Smart Suggestion */}
              <div className="mb-4 p-3.5 rounded-xl bg-[#FFFDF5] border border-amber-300 flex items-start gap-3">
                <div className="w-7 h-7 rounded-lg overflow-hidden bg-white border border-amber-400 flex-shrink-0">
                  <Image
                    src="/meowtor-avatar.svg"
                    alt="Meowtor"
                    width={28}
                    height={28}
                    className="object-cover"
                  />
                </div>
                <div>
                  <div className="text-xs font-bold text-slate-900">Meowtor Recommendation:</div>
                  <p className="text-xs text-slate-700 mt-0.5 leading-relaxed">
                    &ldquo;Nya~ I analyzed your upcoming CS162 midterm schedule! Would you like to focus on Left-Right double rotations and Red-Black tree properties?&rdquo;
                  </p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <button
                      onClick={() => setTopic("CS162: AVL Tree Left-Right Rotations & Rebalancing")}
                      className="px-2.5 py-1 rounded bg-amber-100 hover:bg-amber-200 text-amber-900 border border-amber-300 text-[11px] font-bold cursor-pointer"
                    >
                      + Use AVL Rotation Topic
                    </button>
                    <button
                      onClick={() => setTopic("CS162: Graph Traversal BFS vs DFS Proofs")}
                      className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 text-[11px] font-semibold cursor-pointer"
                    >
                      + Use Graph Traversal Topic
                    </button>
                  </div>
                </div>
              </div>

              {/* Topic Input */}
              <div className="space-y-3">
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                    Target Session Topic:
                  </label>
                  <input
                    type="text"
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    className="w-full px-3.5 py-2 rounded-lg bg-slate-50 border border-slate-300 text-slate-900 text-xs font-medium focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                    Specific Questions or Problem Code:
                  </label>
                  <textarea
                    rows={3}
                    value={briefNotes}
                    onChange={(e) => setBriefNotes(e.target.value)}
                    className="w-full px-3.5 py-2 rounded-lg bg-slate-50 border border-slate-300 text-slate-900 text-xs font-medium focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900"
                  />
                </div>
              </div>

            </div>
            )}

          </div>

          {/* Right Column (1 Col): Booking Confirmation Summary Card */}
          <div className="lg:col-span-1">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs sticky top-20">
              <h2 className="text-sm font-extrabold text-slate-900 pb-2.5 border-b border-slate-100">
                Session Summary
              </h2>

              {/* Mentor Snapshot */}
              <div className="mt-3.5 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center text-sm font-black border border-slate-300">
                  HL
                </div>
                <div>
                  <div className="flex items-center gap-1">
                    <span className="text-xs font-bold text-slate-900">Hao Lam</span>
                    <Verify size={13} className="text-emerald-700" weight="Filled" />
                  </div>
                  <div className="text-[11px] text-slate-500">HCMUS • Computer Science</div>
                  <div className="text-[10px] text-emerald-800 font-semibold flex items-center gap-1 mt-0.5">
                    <Star size={11} className="text-amber-500" weight="Filled" />
                    <span>4.95 Rating (42 Sessions)</span>
                  </div>
                </div>
              </div>

              {/* Mentee (Logged-in User) */}
              <div className="mt-3 p-2.5 rounded-lg bg-slate-50 border border-slate-200 flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-slate-800 text-white flex items-center justify-center text-xs font-bold">
                  AT
                </div>
                <div>
                  <div className="text-[11px] font-bold text-slate-900">Anh Tri (Learner)</div>
                  <div className="text-[10px] text-slate-500">Year 2 CS • ID: 24127567</div>
                </div>
              </div>

              {/* Session Meta */}
              <div className="mt-4 space-y-2.5 text-xs border-t border-slate-100 pt-3">
                <div className="flex justify-between">
                  <span className="text-slate-500">Date:</span>
                  <span className="font-bold text-slate-900">Saturday, Oct 24, 2026</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Time:</span>
                  <span className="font-bold text-slate-900">14:00 - 15:00 (60 mins)</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Platform:</span>
                  <span className="font-bold text-emerald-800">Mentora shared workspace</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Audio Surveillance:</span>
                  <span className="font-bold text-emerald-800">0% (Strictly Private)</span>
                </div>
                <div className="flex justify-between pt-2 border-t border-slate-100">
                  <span className="text-slate-500 font-semibold">Fee / Exchange:</span>
                  <span className="font-black text-slate-900 text-sm">0 VND (Peer Credit)</span>
                </div>
              </div>

              {/* Confirm & Transition CTA */}
              <div className="mt-5 pt-3 border-t border-slate-100">
                {state === "brief-intake" ? (
                  <span
                    aria-disabled="true"
                    className="w-full py-2.5 rounded-lg bg-slate-200 text-slate-500 font-bold text-xs flex items-center justify-center gap-2 cursor-not-allowed"
                  >
                    <Clock size={15} />
                    <span>Paused · attach or skip brief</span>
                  </span>
                ) : (
                  <Link
                    href="/booking?state=confirmed"
                    className="w-full py-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs transition-colors flex items-center justify-center gap-2"
                  >
                    <ShieldTick size={15} weight="Filled" />
                    <span>Confirm booking</span>
                    <span>→</span>
                  </Link>
                )}
                <p className="text-[10px] text-center text-slate-400 mt-2.5">
                  Calendar invite (.ics) and workspace link sent on confirmation. No video; notes + whiteboard only.
                </p>
              </div>

            </div>
          </div>

        </div>

      </div>
    </div>
  );
}

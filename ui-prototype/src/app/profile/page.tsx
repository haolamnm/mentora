"use client";

import Link from "next/link";
import { useState } from "react";
import Image from "next/image";
import {
  ArrowLeft,
  Calendar,
  Verify,
  TickCircle,
  CloseCircle,
  Star,
  MedalStar,
  Chat,
  Document,
  Clock,
} from "reicon-react";
import { Banner, StateSwitcher } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

export default function ProfilePage() {
  // UC-02 alt 4a: mentor not yet verified -> badge hidden, profile flagged as pending
  const unverified = useUiState(["main", "unverified"] as const, "main") === "unverified";
  const name = unverified ? "Tuan Kiet" : "Hao Lam";
  const [activeTab, setActiveTab] = useState<"scope" | "credentials" | "reviews">("scope");

  const canTeachList = [
    {
      course: "CS162: Data Structures & Algorithms",
      grade: "9.8 / 10 (A+)",
      proof: "Official HCMUS Transcript Verified",
      details: "AVL Trees, Red-Black Trees, Graph Traversals, Big-O Complexity, LeetCode patterns.",
    },
    {
      course: "MTH251: Discrete Mathematics",
      grade: "9.0 / 10 (A)",
      proof: "Portal Verified Fall 2024",
      details: "Propositional logic, mathematical induction, recurrence relations, graph theory.",
    },
    {
      course: "C++ Systems Programming & Debugging",
      grade: "Honor Student",
      proof: "Verified Hackathon Finalist",
      details: "Pointer manipulation, Valgrind memory leak debugging, dynamic allocation, OOP architecture.",
    },
  ];

  const outOfScopeList = [
    {
      title: "Machine Learning & Deep Learning",
      reason: "Coursework scheduled for Year 4; will only tutor subjects with verified personal mastery.",
    },
    {
      title: "Writing Homework Assignments or Exam Take-Homes",
      reason: "Violates Mentora Honor Code. Mentoring focuses strictly on Socratic diagnostic understanding.",
    },
    {
      title: "Hardware / Assembly Architecture (CS105)",
      reason: "Outside primary specialization domain.",
    },
  ];

  const testimonials = [
    {
      author: "Anh Tri Le",
      university: "HCMUS (Year 2, ID: 24127567)",
      course: "CS162 AVL Tree Midterm Prep",
      rating: 5,
      date: "Oct 12, 2026",
      comment: "Hao explained double rotations using ASCII diagrams and guided me through coding rotateRight in 20 minutes! Passed my midterm with an 8.5 thanks to him.",
    },
    {
      author: "Duc Nguyen",
      university: "HCMUT (Year 2)",
      course: "Discrete Math Logic Induction",
      rating: 5,
      date: "Oct 04, 2026",
      comment: "Extremely patient and structured. Did not just give me answers, but asked guiding questions until I solved the proof myself.",
    },
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto">
        
        {/* Navigation Breadcrumb */}
        <div className="mb-4 flex items-center justify-between">
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition-colors"
          >
            <ArrowLeft size={14} />
            <span>Back to Social Feed</span>
          </Link>
          <div className="flex items-center gap-2">
            <span className="text-xs px-2 py-0.5 rounded bg-white text-slate-600 border border-slate-200 font-mono">
              @haolam.hcmus
            </span>
          </div>
        </div>

        {unverified && (
          <Banner
            tone="warning"
            className="mb-4"
            icon={<Clock size={16} weight="Filled" />}
            title="Verification pending: credentials not yet checked by an admin"
          >
            You can browse this profile and book, but grades and certificates below are self-reported until a Mentora
            admin approves them (usually within 24 hours). The verified badge is hidden until then.
          </Banner>
        )}

        {/* LinkedIn-Style Academic Profile Card */}
        <div className="rounded-2xl border border-slate-200 bg-white shadow-2xs overflow-hidden mb-6">
          
          {/* Solid Academic Banner (Zero Gradient) */}
          <div className="h-32 sm:h-36 bg-slate-900 relative">
            <div className={`absolute top-3 right-3 flex gap-2 ${unverified ? "hidden" : ""}`}>
              <span className="px-2.5 py-1 rounded bg-white/95 text-slate-900 border border-slate-300 text-xs font-bold shadow-2xs flex items-center gap-1">
                <MedalStar size={13} className="text-amber-500" weight="Filled" />
                <span>Top 5% Mentor</span>
              </span>
            </div>
          </div>

          {/* Profile Identity Bar */}
          <div className="px-6 pb-6 pt-0 relative">
            <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
              
              {/* Avatar (Overlapping banner) & Info */}
              <div className="flex flex-col sm:flex-row sm:items-end gap-4">
                <div className="relative -mt-14 sm:-mt-16 flex-shrink-0">
                  <div className="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl bg-slate-900 ring-4 ring-white shadow-md flex items-center justify-center text-white text-2xl font-black border border-slate-300">
                    {unverified ? "TK" : "HL"}
                  </div>
                  <div className="absolute -bottom-1.5 -right-1.5 w-6 h-6 rounded-full bg-emerald-600 data-[hidden=true]:hidden border-2 border-white flex items-center justify-center text-white shadow-xs" data-hidden={unverified}>
                    <Verify size={14} weight="Filled" />
                  </div>
                </div>

                <div className="pt-2 sm:pt-0 sm:pb-1">
                  <div className="flex items-center gap-2">
                    <h1 className="text-xl sm:text-2xl font-black text-slate-900">{name}</h1>
                    {unverified ? (
                      <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-900 border border-amber-300 text-xs font-bold flex items-center gap-1">
                        <Clock size={12} /> Pending verification
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-bold">
                        Verified Scholar
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-600 font-medium mt-0.5">
                    Computer Science (Year 3) • VNU-HCM University of Science
                  </p>
                  <div className="flex flex-wrap items-center gap-3 mt-1.5 text-xs text-slate-500 font-medium">
                    <span className="text-amber-800 font-bold flex items-center gap-1">
                      <Star size={12} className="text-amber-500" weight="Filled" />
                      <span>{unverified ? "New mentor · 0 sessions" : "4.95 / 5.0 (42 Sessions)"}</span>
                    </span>
                    <span>•</span>
                    <span className="text-emerald-800 font-bold">GPA: 3.82 / 4.0</span>
                    <span>•</span>
                    <span>450 Koban Tokens</span>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-2 pt-2">
                <Link
                  href="/booking"
                  className="px-5 py-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs transition-colors flex items-center gap-1.5"
                >
                  <Calendar size={14} />
                  <span>Book Session (4 Slots)</span>
                </Link>
                <button className="px-4 py-2.5 rounded-lg bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 font-bold text-xs transition-colors flex items-center gap-1.5">
                  <Chat size={14} />
                  <span>Message</span>
                </button>
              </div>

            </div>
          </div>

          {/* Social Tabs */}
          <div className="px-6 border-t border-slate-200 flex gap-6 text-xs font-bold overflow-x-auto">
            <button
              onClick={() => setActiveTab("scope")}
              className={`py-3 border-b-2 transition-colors whitespace-nowrap ${
                activeTab === "scope"
                  ? "border-slate-900 text-slate-900 font-extrabold"
                  : "border-transparent text-slate-500 hover:text-slate-900"
              }`}
            >
              Mentor Scope (Can Teach vs Out of Scope)
            </button>
            <button
              onClick={() => setActiveTab("credentials")}
              className={`py-3 border-b-2 transition-colors whitespace-nowrap ${
                activeTab === "credentials"
                  ? "border-slate-900 text-slate-900 font-extrabold"
                  : "border-transparent text-slate-500 hover:text-slate-900"
              }`}
            >
              Verified Transcripts &amp; Badges
            </button>
            <button
              onClick={() => setActiveTab("reviews")}
              className={`py-3 border-b-2 transition-colors whitespace-nowrap ${
                activeTab === "reviews"
                  ? "border-slate-900 text-slate-900 font-extrabold"
                  : "border-transparent text-slate-500 hover:text-slate-900"
              }`}
            >
              Learner Reviews (42)
            </button>
          </div>

        </div>

        {/* Tab Content: Mentor Scope */}
        {activeTab === "scope" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-12">
            
            {/* What I Can Teach (In-Scope) */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <TickCircle size={18} className="text-emerald-600" weight="Filled" />
                  <h2 className="text-sm font-extrabold text-slate-900">What I Can Teach {unverified ? "(Self-reported)" : "(Verified)"}</h2>
                </div>
                <span className="text-[10px] font-bold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  Transcript Attached
                </span>
              </div>

              <div className="space-y-3">
                {canTeachList.map((item, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                    <div className="flex items-start justify-between gap-2">
                      <h3 className="text-xs font-bold text-slate-900">{item.course}</h3>
                      <span className="text-[11px] font-bold text-emerald-800 bg-white px-2 py-0.2 rounded border border-emerald-200">
                        {item.grade}
                      </span>
                    </div>
                    <div className="text-[10px] text-amber-800 font-semibold mt-0.5">
                      {item.proof}
                    </div>
                    <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                      {item.details}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Strictly Out of Scope */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <CloseCircle size={18} className="text-rose-600" weight="Filled" />
                  <h2 className="text-sm font-extrabold text-slate-900">Strictly Out of Scope</h2>
                </div>
                <span className="text-[10px] font-bold text-rose-800 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
                  Academic Integrity
                </span>
              </div>

              <div className="space-y-3">
                {outOfScopeList.map((item, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                    <h3 className="text-xs font-bold text-rose-900">{item.title}</h3>
                    <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                      {item.reason}
                    </p>
                  </div>
                ))}
              </div>

              <div className="mt-4 p-3 rounded-xl bg-[#FFFDF5] border border-amber-300 flex items-start gap-2.5">
                <div className="w-7 h-7 rounded-lg overflow-hidden bg-white border border-amber-400 flex-shrink-0">
                  <Image
                    src="/meowtor-avatar.svg"
                    alt="Meowtor"
                    width={28}
                    height={28}
                    className="object-cover"
                  />
                </div>
                <div className="text-xs text-slate-700 leading-relaxed font-medium">
                  <strong className="text-amber-950 font-bold">Meowtor Policy: </strong>
                  Mentora mandates explicit teaching boundaries to protect students and uphold university honor codes.
                </div>
              </div>
            </div>

          </div>
        )}

        {/* Tab Content: Credentials */}
        {activeTab === "credentials" && (
          <div className="p-5 rounded-2xl border border-slate-200 bg-white mb-12 shadow-2xs">
            <h2 className="text-sm font-bold text-slate-900 mb-3">Official Verification Records</h2>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-center">
                <div className="flex justify-center mb-1 text-slate-800">
                  <Verify size={28} className="text-emerald-600" weight="Filled" />
                </div>
                <div className="text-xs font-bold text-slate-900">HCMUS Portal Seal</div>
                <div className="text-xs text-emerald-800 font-bold mt-0.5">Student ID: 2212****</div>
                <div className="text-[10px] text-slate-500 mt-1">Verified via VNU Edu Portal</div>
              </div>
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-center">
                <div className="flex justify-center mb-1 text-slate-800">
                  <Document size={28} className="text-amber-600" />
                </div>
                <div className="text-xs font-bold text-slate-900">Official Transcript</div>
                <div className="text-xs text-amber-800 font-bold mt-0.5">CS162 Grade: 9.8 / 10</div>
                <div className="text-[10px] text-slate-500 mt-1">Verified Spring Semester 2025</div>
              </div>
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-center">
                <div className="flex justify-center mb-1 text-slate-800">
                  <MedalStar size={28} className="text-indigo-600" weight="Filled" />
                </div>
                <div className="text-xs font-bold text-slate-900">Hackathon Finalist</div>
                <div className="text-xs text-indigo-800 font-bold mt-0.5">Top 10 Vietnam 2025</div>
                <div className="text-[10px] text-slate-500 mt-1">Organized by Google Devs</div>
              </div>
            </div>
          </div>
        )}

        {/* Tab Content: Reviews */}
        {activeTab === "reviews" && (
          <div className="space-y-3 mb-12">
            {testimonials.map((t, idx) => (
              <div key={idx} className="p-4 rounded-2xl border border-slate-200 bg-white shadow-2xs">
                <div className="flex items-center justify-between mb-1.5">
                  <div>
                    <h3 className="text-xs font-bold text-slate-900">{t.author}</h3>
                    <div className="text-[11px] text-slate-500">{t.university} • {t.course}</div>
                  </div>
                  <div className="flex items-center text-amber-500">
                    {[...Array(t.rating)].map((_, i) => (
                      <Star key={i} size={13} weight="Filled" />
                    ))}
                  </div>
                </div>
                <p className="text-xs text-slate-700 leading-relaxed mt-2">&ldquo;{t.comment}&rdquo;</p>
                <div className="text-[10px] text-slate-400 mt-2 font-medium">{t.date}</div>
              </div>
            ))}
          </div>
        )}

      </div>
      <StateSwitcher
        current={unverified ? "unverified" : "main"}
        states={[
          { id: "main", label: "Main · Mentor profile" },
          { id: "unverified", label: "Alt 4a · Unverified mentor" },
        ]}
      />
    </div>
  );
}

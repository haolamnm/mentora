"use client";

import Link from "next/link";
import { useState } from "react";
import Image from "next/image";
import {
  ArrowLeft,
  Flash,
  DocumentDownload,
  Restart,
  TickCircle,
  Star,
  Calendar,
  Cards,
} from "reicon-react";

export default function PostSessionPage() {
  const [currentCard, setCurrentCard] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [starRating, setStarRating] = useState(5);
  const [selectedEndorsements, setSelectedEndorsements] = useState<string[]>([
    "Clear Explanations",
    "Patient",
    "On Time",
  ]);
  const [planTasks, setPlanTasks] = useState([
    { day: "Day 1 (Tomorrow)", task: "Re-code rotateRight from memory without looking at notes", done: true },
    { day: "Day 2 (Oct 26)", task: "Solve LeetCode #110 (Balanced Binary Tree) using AVL height logic", done: false },
    { day: "Day 3 (Oct 28)", task: "Complete the 4 active-recall flashcards self-test before class", done: false },
  ]);

  const flashcards = [
    {
      id: 1,
      question: "When is a Left-Right (LR) double rotation required in an AVL Tree?",
      answer: "When a new node is inserted into the RIGHT subtree of the LEFT child, creating a balance factor of +2 at the ancestor. First rotate left on the child, then rotate right on the ancestor.",
      tag: "AVL Tree Balancing",
    },
    {
      id: 2,
      question: "What are the only valid Balance Factor values in a strictly balanced AVL Tree?",
      answer: "Valid Balance Factors are strictly {-1, 0, 1}. Any balance factor of +2 or -2 triggers an immediate rotation.",
      tag: "Tree Invariants",
    },
    {
      id: 3,
      question: "What is the Big-O Time Complexity of rotateRight(Node* y)?",
      answer: "O(1) Constant Time. Only a fixed number of pointer rewires and height recalculations are performed.",
      tag: "Complexity Proof",
    },
    {
      id: 4,
      question: "Why is a double rotation mandatory when grandchild insertion sign differs?",
      answer: "Because a single rotation would shift the taller subtree to the opposite side without reducing the maximum height difference.",
      tag: "Rotation Theory",
    },
  ];

  const toggleTask = (index: number) => {
    const updated = [...planTasks];
    updated[index].done = !updated[index].done;
    setPlanTasks(updated);
  };

  const toggleEndorsement = (tag: string) => {
    if (selectedEndorsements.includes(tag)) {
      setSelectedEndorsements(selectedEndorsements.filter((t) => t !== tag));
    } else {
      setSelectedEndorsements([...selectedEndorsements, tag]);
    }
  };

  const handleNextCard = () => {
    setIsFlipped(false);
    setCurrentCard((currentCard + 1) % flashcards.length);
  };

  const activeFlashcard = flashcards[currentCard];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto">
        
        {/* Navigation Breadcrumb */}
        <div className="mb-4 flex items-center justify-between">
          <Link
            href="/study-room"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition-colors"
          >
            <ArrowLeft size={14} />
            <span>Back to Study Room</span>
          </Link>
          <span className="text-xs px-2.5 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-300 font-bold flex items-center gap-1">
            <TickCircle size={13} weight="Filled" className="text-emerald-600" />
            <span>Session Completed Successfully</span>
          </span>
        </div>

        {/* Flat Celebration Banner (Zero Gradient) */}
        <div className="rounded-2xl border border-amber-300 bg-[#FFFDF5] p-5 sm:p-6 shadow-2xs mb-6 flex flex-col sm:flex-row items-center justify-between gap-5">
          <div className="flex items-center gap-4">
            <div className="relative w-14 h-14 rounded-xl overflow-hidden border-2 border-amber-400 bg-white flex-shrink-0">
              <Image
                src="/meowtor-avatar.svg"
                alt="Meowtor"
                width={56}
                height={56}
                className="object-cover"
              />
            </div>
            <div>
              <div className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-amber-100 text-amber-900 text-xs font-bold mb-1 border border-amber-300">
                <span>Meowtor Post-Session Synthesis</span>
              </div>
              <h1 className="text-xl sm:text-2xl font-black text-slate-900">
                Session Wrap-Up Completed!
              </h1>
              <p className="text-xs text-slate-600 mt-0.5 font-medium">
                Your notes with <strong className="text-slate-900">Hao Lam (CS162)</strong> have been transformed into structured study assets for Anh Tri.
              </p>
            </div>
          </div>

          <div className="flex gap-2 flex-shrink-0">
            <button className="px-3.5 py-2 rounded-lg bg-white hover:bg-slate-100 text-slate-800 border border-slate-300 text-xs font-bold transition-colors flex items-center gap-1.5 cursor-pointer">
              <DocumentDownload size={14} />
              <span>Download PDF</span>
            </button>
            <Link
              href="/"
              className="px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold transition-colors flex items-center gap-1"
            >
              <span>Return to Feed</span>
              <span>→</span>
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          {/* Left Column (7 Cols): Executive Summary & 3-Day Plan */}
          <div className="lg:col-span-7 space-y-5">
            
            {/* Section 1: Executive Summary */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-2.5 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <Flash size={16} className="text-amber-600" weight="Filled" />
                  <h2 className="text-xs font-black text-slate-900 uppercase tracking-wider">
                    1. Core Concept Takeaways
                  </h2>
                </div>
                <span className="text-[10px] text-slate-500 font-mono">Synthesized via Gemini Flash</span>
              </div>

              <div className="space-y-2.5 text-xs leading-relaxed text-slate-800">
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <div className="font-bold text-slate-900 mb-0.5">Takeaway #1: The Balance Factor Condition</div>
                  <p className="text-slate-600">In an AVL tree, each node maintains: <code className="text-slate-900 font-mono bg-white px-1.5 py-0.2 rounded border border-slate-200 font-bold">Balance Factor = Height(Left) - Height(Right)</code>. Rebalancing is triggered the instant this value reaches ±2.</p>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <div className="font-bold text-slate-900 mb-0.5">Takeaway #2: Left-Right (LR) Double Rotation Rule</div>
                  <p className="text-slate-600">When an insertion occurs in the inside grandchild subtree (Right child of Left child), a single rotation will not resolve the height violation. First rotate Left on the child, then Right on the parent.</p>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <div className="font-bold text-slate-900 mb-0.5">Takeaway #3: O(1) Constant Time Efficiency</div>
                  <p className="text-slate-600">Rotations only rearrange 3 pointer links and recalculate local node heights, without allocating heap memory or traversing the entire tree.</p>
                </div>
              </div>
            </div>

            {/* Section 2: 3-Day Adaptive Study Plan */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-2.5 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <Calendar size={16} className="text-indigo-600" />
                  <h2 className="text-xs font-black text-slate-900 uppercase tracking-wider">
                    2. 3-Day Adaptive Action Plan
                  </h2>
                </div>
                <span className="text-[10px] text-slate-600 font-bold bg-slate-100 px-2 py-0.5 rounded">Spaced Repetition Schedule</span>
              </div>

              <div className="space-y-2">
                {planTasks.map((t, idx) => (
                  <div
                    key={idx}
                    onClick={() => toggleTask(idx)}
                    className={`p-3 rounded-xl border transition-colors cursor-pointer flex items-center justify-between gap-3 ${
                      t.done
                        ? "bg-emerald-50 border-emerald-200 text-slate-600"
                        : "bg-slate-50 border-slate-200 text-slate-900 hover:border-slate-300"
                    }`}
                  >
                    <div className="flex items-center gap-2.5">
                      <span className={`w-4 h-4 rounded flex items-center justify-center text-[10px] font-black ${
                        t.done ? "bg-emerald-600 text-white" : "border border-slate-300 bg-white"
                      }`}>
                        {t.done ? <TickCircle size={12} weight="Filled" /> : ""}
                      </span>
                      <div>
                        <div className="text-[11px] font-bold text-slate-900">{t.day}</div>
                        <div className={`text-xs ${t.done ? "line-through text-slate-400" : "font-medium"}`}>
                          {t.task}
                        </div>
                      </div>
                    </div>
                    <span className="text-[10px] text-slate-500 font-mono">
                      {t.done ? "Done" : "Pending"}
                    </span>
                  </div>
                ))}
              </div>
            </div>

          </div>

          {/* Right Column (5 Cols): Flashcards & Peer Review */}
          <div className="lg:col-span-5 space-y-5">
            
            {/* Section 3: Interactive Active-Recall Flashcards */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-2.5 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <Cards size={16} className="text-amber-600" weight="Filled" />
                  <h2 className="text-xs font-black text-slate-900 uppercase tracking-wider">
                    3. Active Recall Flashcards
                  </h2>
                </div>
                <span className="text-[10px] font-mono text-slate-600 font-bold">
                  Card {currentCard + 1} of {flashcards.length}
                </span>
              </div>

              {/* Flat Card Container */}
              <div
                onClick={() => setIsFlipped(!isFlipped)}
                className="w-full min-h-[200px] rounded-xl border-2 border-slate-300 bg-white p-5 flex flex-col justify-between cursor-pointer hover:border-slate-400 shadow-2xs transition-all relative group"
              >
                <div className="flex items-center justify-between text-[11px]">
                  <span className="px-2 py-0.2 rounded bg-slate-100 text-slate-700 font-bold border border-slate-200">
                    {activeFlashcard.tag}
                  </span>
                  <span className="text-slate-500 group-hover:text-slate-900 font-medium flex items-center gap-1">
                    <Restart size={12} />
                    <span>{isFlipped ? "View Question" : "Click to Reveal Answer"}</span>
                  </span>
                </div>

                <div className="my-auto py-3">
                  {isFlipped ? (
                    <div>
                      <div className="text-[10px] uppercase font-bold text-emerald-800 tracking-wider mb-1">
                        Answer &amp; Explanation:
                      </div>
                      <p className="text-xs text-slate-800 font-medium leading-relaxed">
                        {activeFlashcard.answer}
                      </p>
                    </div>
                  ) : (
                    <div>
                      <div className="text-[10px] uppercase font-bold text-amber-900 tracking-wider mb-1">
                        Question:
                      </div>
                      <h3 className="text-sm font-bold text-slate-900 leading-relaxed">
                        {activeFlashcard.question}
                      </h3>
                    </div>
                  )}
                </div>

                <div className="text-[10px] text-slate-400 text-center pt-2 border-t border-slate-100 font-medium">
                  Spaced Repetition: SuperMemo SM-2
                </div>
              </div>

              {/* Self Assessment Rating Buttons */}
              <div className="mt-3.5 grid grid-cols-3 gap-2">
                <button
                  onClick={handleNextCard}
                  className="py-2 px-1 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-800 text-xs font-bold border border-rose-200 transition-colors cursor-pointer"
                >
                  Hard (1 Day)
                </button>
                <button
                  onClick={handleNextCard}
                  className="py-2 px-1 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-900 text-xs font-bold border border-amber-200 transition-colors cursor-pointer"
                >
                  Good (3 Days)
                </button>
                <button
                  onClick={handleNextCard}
                  className="py-2 px-1 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-800 text-xs font-bold border border-emerald-200 transition-colors cursor-pointer"
                >
                  Easy (Mastered)
                </button>
              </div>
            </div>

            {/* Section 4: Peer Rating & Multi-Dimensional Endorsement */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-2xs">
              <div className="flex items-center justify-between pb-2.5 mb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <Star size={16} className="text-amber-500" weight="Filled" />
                  <h2 className="text-xs font-black text-slate-900 uppercase tracking-wider">
                    4. Endorse Hao Lam
                  </h2>
                </div>
                <span className="text-[10px] text-emerald-800 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  Reputation Engine
                </span>
              </div>

              {/* Interactive Stars */}
              <div className="flex items-center gap-2 mb-3">
                <span className="text-xs text-slate-600 font-medium">Rating:</span>
                <div className="flex gap-1 text-lg cursor-pointer">
                  {[1, 2, 3, 4, 5].map((starVal) => (
                    <button
                      key={starVal}
                      type="button"
                      onClick={() => setStarRating(starVal)}
                      className="cursor-pointer"
                    >
                      <Star
                        size={18}
                        weight="Filled"
                        className={starVal <= starRating ? "text-amber-500" : "text-slate-200"}
                      />
                    </button>
                  ))}
                </div>
                <span className="text-xs font-bold text-slate-900 ml-1">({starRating}.0 Stars)</span>
              </div>

              {/* Endorsement Tags */}
              <div className="mb-4">
                <label className="block text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-1.5">
                  Select Competencies:
                </label>
                <div className="flex flex-wrap gap-1.5">
                  {["Clear Explanations", "Patient", "On Time", "Deep Algorithms", "Encouraging"].map((tag) => {
                    const isSelected = selectedEndorsements.includes(tag);
                    return (
                      <button
                        key={tag}
                        onClick={() => toggleEndorsement(tag)}
                        className={`px-2 py-0.5 rounded-lg text-xs font-semibold transition-colors cursor-pointer ${
                          isSelected
                            ? "bg-slate-900 text-white font-bold"
                            : "bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200"
                        }`}
                      >
                        {isSelected ? "✓ " : "+ "}
                        {tag}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Final Submit & Return Button */}
              <Link
                href="/"
                className="w-full py-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs transition-colors flex items-center justify-center gap-2"
              >
                <span>Submit Endorsement &amp; Complete Flow</span>
                <TickCircle size={15} weight="Filled" />
              </Link>
            </div>

          </div>

        </div>

      </div>
    </div>
  );
}

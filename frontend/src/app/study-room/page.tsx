"use client";

import Link from "next/link";
import { useState } from "react";
import Image from "next/image";
import {
  ArrowLeft,
  ShieldCheck,
  Clock,
  CloseSquare,
  Mic,
  MicOff,
  Camera,
  CameraOff,
  ScreenShare,
  Document,
  Bookmark,
} from "reicon-react";

export default function StudyRoomPage() {
  const [activeTab, setActiveTab] = useState<"notes" | "code">("notes");
  const [micOn, setMicOn] = useState(true);
  const [camOn, setCamOn] = useState(true);
  const [bookmarks, setBookmarks] = useState<string[]>([
    "Balance Factor = Height(Left) - Height(Right)",
    "Left-Right double rotation algorithm",
  ]);

  const [notes, setNotes] = useState(`# Session: AVL Tree Balancing & Midterm Walkthrough
Mentor: Hao Lam | Mentee: Anh Tri | Course: CS162

## 1. Problem Identification
- When an insertion unbalances the tree (Balance Factor > 1 or < -1):
- Left-Right (LR) Case occurs when a node is added to the RIGHT subtree of a LEFT child.

## 2. Solution Strategy: Double Rotation
1. First: Left rotation on the left child node.
2. Second: Right rotation on the unbalanced parent node.

## 3. Key Formula to Memorize
Valid Balance Factor: {-1, 0, 1}`);

  const [code, setCode] = useState(`// AVL Tree Right Rotation Implementation
// Time Complexity: O(1)
// Memory Safety: No memory leaks, pointer rewire only

Node* rotateRight(Node* y) {
    Node* x = y->left;
    Node* T2 = x->right;

    // Perform rotation
    x->right = y;
    y->left = T2;

    // Update heights
    y->height = max(height(y->left), height(y->right)) + 1;
    x->height = max(height(x->left), height(x->right)) + 1;

    return x; // New root
}`);

  const addBookmark = () => {
    setBookmarks([...bookmarks, `Key Insight added at 38:15`]);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
      
      {/* Top Header Bar */}
      <header className="bg-white border-b border-slate-200 px-4 sm:px-6 py-2.5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          
          <div className="flex items-center gap-3">
            <Link
              href="/booking"
              className="text-slate-500 hover:text-slate-900 transition-colors text-xs font-bold flex items-center gap-1.5"
            >
              <ArrowLeft size={14} />
              <span>Leave Room</span>
            </Link>
            <div className="h-4 w-px bg-slate-200"></div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xs font-black text-slate-900">Study Room #CS162-8821</h1>
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                <span className="text-[10px] text-emerald-800 font-bold uppercase tracking-wider">Live</span>
              </div>
              <p className="text-[11px] text-slate-500">AVL Tree Rebalance • Hao Lam (Mentor) &amp; Anh Tri (Learner)</p>
            </div>
          </div>

          {/* Privacy Shield Banner */}
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-emerald-50 border border-emerald-300 text-emerald-800 text-xs font-bold">
            <ShieldCheck size={14} weight="Filled" />
            <span>100% Client-Side Privacy: Zero Server Audio/Video Recording</span>
          </div>

          {/* Timer & End Session */}
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1 px-2.5 py-1 rounded bg-slate-100 border border-slate-200 font-mono text-xs font-bold text-slate-800">
              <Clock size={13} className="text-slate-600" />
              <span>38:15 Left</span>
            </div>
            <Link
              href="/post-session"
              className="px-3.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs transition-colors flex items-center gap-1.5"
            >
              <CloseSquare size={14} weight="Filled" />
              <span>End Session &amp; Wrap Up</span>
            </Link>
          </div>

        </div>
      </header>

      {/* Main Split-Pane Workspace */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-0 overflow-hidden">
        
        {/* Left Pane (5 Cols): Video Feeds & Controls */}
        <div className="lg:col-span-5 bg-slate-100/60 p-4 border-r border-slate-200 flex flex-col justify-between space-y-4">
          
          <div className="space-y-3">
            
            {/* Mentor Video Feed */}
            <div className="relative rounded-xl overflow-hidden bg-slate-900 border border-slate-700 aspect-video flex flex-col justify-between p-3">
              <div className="flex items-center justify-between z-10">
                <span className="px-2 py-0.5 rounded bg-slate-950/80 text-[10px] font-bold text-white flex items-center gap-1.5 border border-slate-700">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
                  <span>Hao Lam (Mentor)</span>
                </span>
                <span className="px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-400 text-[9px] font-bold">
                  Speaking
                </span>
              </div>

              {/* Video Graphic Placeholder */}
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-16 h-16 rounded-xl bg-slate-800 text-white flex items-center justify-center text-xl font-black border border-slate-600">
                  HL
                </div>
              </div>

              <div className="flex items-center justify-between z-10 text-[10px] text-slate-400 font-medium">
                <span>HD 1080p • 60 FPS</span>
                <span>P2P Encrypted</span>
              </div>
            </div>

            {/* Mentee Video Feed */}
            <div className="relative rounded-xl overflow-hidden bg-slate-900 border border-slate-700 aspect-video flex flex-col justify-between p-3">
              <div className="flex items-center justify-between z-10">
                <span className="px-2 py-0.5 rounded bg-slate-950/80 text-[10px] font-bold text-white flex items-center gap-1.5 border border-slate-700">
                  <span>Anh Tri (Learner)</span>
                </span>
                <span className="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 text-[9px]">
                  Listening
                </span>
              </div>

              {/* Video Graphic Placeholder */}
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-16 h-16 rounded-xl bg-slate-800 text-white flex items-center justify-center text-xl font-black border border-slate-600">
                  AT
                </div>
              </div>

              <div className="flex items-center justify-between z-10 text-[10px] text-slate-400 font-medium">
                <span>Audio: Clear</span>
                <span>Camera: ON</span>
              </div>
            </div>

          </div>

          {/* Call Bar Controls */}
          <div className="bg-white border border-slate-200 p-2 rounded-xl flex items-center justify-center gap-2">
            <button
              onClick={() => setMicOn(!micOn)}
              className={`p-2 px-3 rounded-lg text-xs font-bold transition-colors flex items-center gap-1.5 cursor-pointer ${
                micOn ? "bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200" : "bg-rose-600 text-white"
              }`}
            >
              {micOn ? <Mic size={14} /> : <MicOff size={14} />}
              <span>{micOn ? "Mic ON" : "Muted"}</span>
            </button>

            <button
              onClick={() => setCamOn(!camOn)}
              className={`p-2 px-3 rounded-lg text-xs font-bold transition-colors flex items-center gap-1.5 cursor-pointer ${
                camOn ? "bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200" : "bg-rose-600 text-white"
              }`}
            >
              {camOn ? <Camera size={14} /> : <CameraOff size={14} />}
              <span>{camOn ? "Video ON" : "Video OFF"}</span>
            </button>

            <button
              className="p-2 px-3 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200 text-xs font-bold flex items-center gap-1.5 cursor-pointer"
            >
              <ScreenShare size={14} />
              <span>Share</span>
            </button>
          </div>

        </div>

        {/* Right Pane (7 Cols): Collaborative Notepad & Code Scratchpad */}
        <div className="lg:col-span-7 bg-white flex flex-col justify-between">
          
          <div>
            {/* Editor Tab Navigation */}
            <div className="px-5 py-2.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
              <div className="flex gap-2">
                <button
                  onClick={() => setActiveTab("notes")}
                  className={`px-3 py-1 rounded-lg text-xs font-bold transition-colors flex items-center gap-1.5 cursor-pointer ${
                    activeTab === "notes"
                      ? "bg-slate-900 text-white"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
                  }`}
                >
                  <Document size={13} />
                  <span>Shared Notes (Markdown)</span>
                </button>
                <button
                  onClick={() => setActiveTab("code")}
                  className={`px-3 py-1 rounded-lg text-xs font-bold transition-colors flex items-center gap-1.5 cursor-pointer ${
                    activeTab === "code"
                      ? "bg-slate-900 text-white"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
                  }`}
                >
                  <span>Live Scratchpad (C++)</span>
                </button>
              </div>

              <div className="flex items-center gap-1.5 text-xs text-emerald-800 font-mono font-bold">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
                <span>Auto-Synced</span>
              </div>
            </div>

            {/* Editor Textarea Area */}
            <div className="p-5">
              {activeTab === "notes" ? (
                <div className="space-y-2">
                  <div className="text-[11px] text-slate-500 font-medium">
                    Markdown Workspace • Instant 2-way sync with Hao Lam
                  </div>
                  <textarea
                    rows={15}
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    className="w-full p-3.5 rounded-xl bg-slate-50 border border-slate-300 font-mono text-xs text-slate-900 leading-relaxed focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900 resize-none"
                  />
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="text-[11px] text-slate-500 font-medium">
                    C++ Scratchpad • Syntax checked
                  </div>
                  <textarea
                    rows={15}
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                    className="w-full p-3.5 rounded-xl bg-slate-900 border border-slate-800 font-mono text-xs text-emerald-300 leading-relaxed focus:outline-none focus:ring-1 focus:ring-emerald-400 resize-none"
                  />
                </div>
              )}
            </div>
          </div>

          {/* Bottom Dock: Meowtor Assistant */}
          <div className="p-3.5 bg-[#FFFDF5] border-t border-amber-300">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              
              <div className="flex items-center gap-2">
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
                  <div className="text-xs font-bold text-slate-900">Meowtor Scribe Active</div>
                  <div className="text-[10px] text-slate-600 font-medium">
                    Tagging highlights for your post-session flashcards.
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={addBookmark}
                  className="px-2.5 py-1.5 rounded-lg bg-white hover:bg-slate-50 text-slate-800 border border-slate-300 text-xs font-bold transition-colors flex items-center gap-1.5 cursor-pointer"
                >
                  <Bookmark size={13} weight="Filled" className="text-amber-600" />
                  <span>Bookmark ({bookmarks.length})</span>
                </button>
                <Link
                  href="/post-session"
                  className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold transition-colors flex items-center gap-1"
                >
                  <span>End &amp; Generate Flashcards</span>
                  <span>→</span>
                </Link>
              </div>

            </div>
          </div>

        </div>

      </div>

    </div>
  );
}

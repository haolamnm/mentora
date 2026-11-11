"use client";

import Link from "next/link";
import {
  DocumentUpload,
  DocumentText,
  TickCircle,
  Danger,
  Refresh,
  Timer,
  CloudUpload,
  Folder,
  DocumentDownload,
  Lock,
  Eye,
} from "reicon-react";
import { Banner, Card, CardTitle, PageHeader, StateSwitcher, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

const STATES = ["main", "success", "expired", "failed"] as const;

const input = "w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-xs font-semibold text-slate-900 focus:bg-white focus:outline-none focus:ring-1 focus:ring-slate-900 disabled:text-slate-500";

const LIBRARY = [
  { t: "AVL & Red-Black cheat sheet", c: "CS162 · Week 7", d: 0, isNew: true },
  { t: "Midterm 2025 walkthrough", c: "CS162 · Week 8", d: 214 },
  { t: "Graph traversal patterns", c: "CS162 · Week 10", d: 158 },
];

export default function UploadResourcePage() {
  const state = useUiState(STATES, "main");

  const progress = state === "main" ? 68 : state === "success" ? 100 : state === "expired" ? 41 : 73;
  const bar = state === "failed" ? "bg-rose-500" : state === "success" ? "bg-emerald-500" : "bg-indigo-600";

  return (
    <div className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto">
        <PageHeader
          eyebrow="Mentor · UC-07"
          title="Upload a course resource"
          subtitle="Share a cheat sheet or past-exam walkthrough. Files go straight to secure storage and appear in the course library once you confirm the details."
          right={<Link href="/mentor/profile/edit" className={btn.secondary}><Folder size={14} /> My library (12)</Link>}
        />

        {state === "expired" && (
          <Banner tone="info" className="mb-6" icon={<Timer size={16} />} title="Upload link expired, so we issued a fresh one and resumed">
            Secure upload links last 10 minutes. Your file is continuing from 41% with a new link; you don&apos;t need to do
            anything.
          </Banner>
        )}
        {state === "failed" && (
          <Banner
            role="alert"
            tone="danger"
            className="mb-6"
            icon={<Danger size={16} weight="Filled" />}
            title="Upload failed at 73%"
            action={<button className={btn.primary}><Refresh size={14} /> Retry upload</button>}
          >
            The connection to storage dropped. Nothing was published and no library entry was created. Retry to start a
            fresh, secure upload.
          </Banner>
        )}
        {state === "success" && (
          <Banner
            tone="success"
            className="mb-6"
            icon={<TickCircle size={16} weight="Filled" />}
            title="Live in the CS162 library"
            action={<button className={btn.secondary}><Eye size={14} /> View in library</button>}
          >
            &ldquo;AVL &amp; Red-Black cheat sheet&rdquo; is now visible to CS162 students. Download counter started at 0.
          </Banner>
        )}

        <div className="grid lg:grid-cols-[1fr_320px] gap-6">
          <div className="space-y-6">
            <Card>
              <CardTitle icon={<DocumentUpload size={16} />} right={<span className="text-[10px] font-bold text-slate-500">PDF only · ≤ 50 MB</span>}>
                1 · File
              </CardTitle>
              <div className="flex items-center gap-4 p-4 rounded-xl border border-slate-200 bg-slate-50">
                <span className="w-12 h-14 rounded-lg bg-white border border-slate-300 flex flex-col items-center justify-center text-rose-600">
                  <DocumentText size={20} />
                  <span className="text-[9px] font-black">PDF</span>
                </span>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <div className="text-sm font-bold text-slate-900 truncate">CS162_AVL_RB_cheatsheet_v3.pdf</div>
                    <div className={`text-xs font-bold ${state === "failed" ? "text-rose-700" : state === "success" ? "text-emerald-700" : "text-slate-700"}`}>
                      {state === "failed" ? "Failed" : state === "success" ? "Uploaded" : `${progress}%`}
                    </div>
                  </div>
                  <div className="mt-2 h-2 rounded-full bg-slate-200 overflow-hidden" role="progressbar" aria-valuenow={progress} aria-valuemin={0} aria-valuemax={100}>
                    <div className={`h-full ${bar}`} style={{ width: `${progress}%` }} />
                  </div>
                  <div className="mt-1.5 text-[11px] text-slate-500 flex justify-between">
                    <span>
                      {state === "success"
                        ? "8.4 MB · stored"
                        : state === "failed"
                        ? "6.1 of 8.4 MB · connection lost"
                        : state === "expired"
                        ? "3.4 of 8.4 MB · resumed with new link"
                        : "5.7 of 8.4 MB · ~4 s left"}
                    </span>
                    <span className="flex items-center gap-1"><Lock size={11} /> Direct to storage</span>
                  </div>
                </div>
              </div>
              <div className="mt-3 rounded-xl border-2 border-dashed border-slate-300 py-4 text-center text-xs text-slate-500">
                <CloudUpload size={18} className="mx-auto mb-1 text-slate-400" />
                Drop another PDF to replace
              </div>
            </Card>

            <Card>
              <CardTitle icon={<DocumentText size={16} />}>2 · Details</CardTitle>
              <div className="grid sm:grid-cols-2 gap-4">
                <label className="block sm:col-span-2">
                  <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">Title *</span>
                  <input className={input} defaultValue="AVL & Red-Black cheat sheet" disabled={state === "success"} />
                </label>
                <label className="block">
                  <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">Course code *</span>
                  <select className={input} defaultValue="CS162" disabled={state === "success"}>
                    <option>CS162</option>
                    <option>MTH251</option>
                  </select>
                </label>
                <label className="block">
                  <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">Week / topic</span>
                  <select className={input} defaultValue="w7" disabled={state === "success"}>
                    <option value="w7">Week 7 · Balanced trees</option>
                    <option value="w8">Week 8 · Midterm review</option>
                  </select>
                </label>
                <label className="block sm:col-span-2">
                  <span className="block text-[11px] font-bold text-slate-700 uppercase tracking-wider mb-1">Type</span>
                  <div className="flex gap-2">
                    {["Cheat sheet", "Past-exam walkthrough", "Notes"].map((t, i) => (
                      <span key={t} className={`px-3 py-1.5 rounded-full text-[11px] font-bold border ${i === 0 ? "bg-slate-900 text-white border-slate-900" : "bg-white text-slate-600 border-slate-300"}`}>{t}</span>
                    ))}
                  </div>
                </label>
              </div>
              <div className="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between gap-3">
                <span className="text-[11px] text-slate-500">
                  {state === "failed" ? "Details are kept on this page only until the file uploads." : "Saved to the library only after the upload completes."}
                </span>
                {state === "success" ? (
                  <button className={btn.secondary}><DocumentUpload size={14} /> Upload another</button>
                ) : (
                  <span className={btn.disabled} aria-disabled="true">
                    {state === "failed" ? "Retry upload to publish" : "Publish when upload finishes"}
                  </span>
                )}
              </div>
            </Card>
          </div>

          <aside className="space-y-4">
            <Card>
              <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-3">CS162 library</div>
              <ul className="space-y-2">
                {LIBRARY.filter((r) => state === "success" || !r.isNew).map((r) => (
                  <li key={r.t} className={`p-3 rounded-xl border ${r.isNew ? "border-emerald-300 bg-emerald-50" : "border-slate-200 bg-slate-50"}`}>
                    <div className="flex items-center justify-between gap-2">
                      <div className="text-xs font-bold text-slate-900">{r.t}</div>
                      {r.isNew && <span className="text-[9px] font-black uppercase bg-emerald-600 text-white px-1.5 py-0.5 rounded">New</span>}
                    </div>
                    <div className="text-[11px] text-slate-500 flex items-center justify-between mt-0.5">
                      <span>{r.c}</span>
                      <span className="flex items-center gap-1"><DocumentDownload size={11} /> {r.d}</span>
                    </div>
                  </li>
                ))}
              </ul>
            </Card>
            <div className="rounded-2xl bg-white border border-slate-200 p-4 text-xs text-slate-600 leading-relaxed">
              <div className="font-bold text-slate-900 mb-1">Good resources</div>
              Explain the <em>why</em>, cite the course week, and never include answers to currently graded assignments.
            </div>
          </aside>
        </div>
      </div>
      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main 1–2 · Uploading" },
          { id: "success", label: "Main 3 · Published" },
          { id: "expired", label: "Alt 1a · URL expired" },
          { id: "failed", label: "Alt 2a · Upload failed" },
        ]}
      />
    </div>
  );
}

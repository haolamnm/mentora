"use client";

import {
  ShieldTick,
  TickCircle,
  CloseCircle,
  Danger,
  Clock,
  DocumentText,
  SearchZoomIn,
  Verify,
  User,
} from "reicon-react";
import Link from "next/link";
import { Modal, StateSwitcher, Toast, btn } from "@/components/ui/Proto";
import { useUiState } from "@/lib/useUiState";

/**
 * UC-10 Verify Mentor Credentials (admin)
 * main     – review uploaded credentials against the claimed grades
 * approved – step 2: badge enabled, applicant notified
 * reject   – alt 2a: reject with a mandatory reason
 */
const STATES = ["main", "approved", "reject"] as const;

const QUEUE = [
  { n: "Tuan Kiet", s: "HCMUS · Chemistry Y1", wait: "3 h", files: 2 },
  { n: "Quynh Anh", s: "THPT Lê Hồng Phong · Lớp 12", wait: "9 h", files: 1 },
  { n: "Bao Tran", s: "UEH · Economics Y2", wait: "14 h", files: 3 },
  { n: "Minh Chau", s: "HCMUT · Mechanical Y3", wait: "21 h", files: 2, urgent: true },
];

const CLAIMS = [
  { c: "CS162 Data Structures", claimed: "9.8", doc: "9.8", ok: true },
  { c: "MTH251 Discrete Math", claimed: "9.0", doc: "9.0", ok: true },
  { c: "CS201 OOP", claimed: "9.3", doc: "—", ok: false },
];

export default function AdminVerificationPage() {
  const state = useUiState(STATES, "main");
  const approved = state === "approved";

  return (
    <div className="min-h-screen bg-slate-100 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex flex-wrap items-end justify-between gap-4 mb-5">
          <div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-indigo-700">Admin · UC-10</div>
            <h1 className="text-2xl font-black tracking-tight text-slate-900">Credential verification</h1>
            <p className="text-sm text-slate-600">Check each document against what the mentor claims before granting the verified badge.</p>
          </div>
          <div className="flex gap-2 text-xs font-bold">
            <span className="px-3 py-1.5 rounded-lg bg-white border border-slate-300 text-slate-700">{approved ? 4 : 5} pending</span>
            <span className="px-3 py-1.5 rounded-lg bg-white border border-slate-300 text-slate-700 flex items-center gap-1"><Clock size={13} /> Target &lt; 24 h</span>
          </div>
        </div>

        <div className="grid lg:grid-cols-[260px_1fr_320px] gap-4">
          {/* Queue */}
          <aside className="rounded-2xl bg-white border border-slate-200 overflow-hidden self-start">
            <div className="px-4 py-3 border-b border-slate-200 text-[11px] font-bold uppercase tracking-wider text-slate-500">Queue · oldest first</div>
            <ul>
              <li className={`px-4 py-3 border-l-4 ${approved ? "border-emerald-500 bg-emerald-50" : "border-indigo-600 bg-indigo-50"}`}>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-bold text-slate-900">Hao Lam</span>
                  {approved ? (
                    <span className="text-[10px] font-bold text-emerald-800 flex items-center gap-1"><Verify size={12} weight="Filled" /> Verified</span>
                  ) : (
                    <span className="text-[10px] font-bold text-indigo-800">Reviewing</span>
                  )}
                </div>
                <div className="text-[11px] text-slate-600">HCMUS · Computer Science Y3</div>
              </li>
              {QUEUE.map((q) => (
                <li key={q.n} className="px-4 py-3 border-l-4 border-transparent border-t border-t-slate-100">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-900">{q.n}</span>
                    <span className={`text-[10px] font-bold ${q.urgent ? "text-rose-700" : "text-slate-500"}`}>{q.wait}</span>
                  </div>
                  <div className="text-[11px] text-slate-500">{q.s} · {q.files} files</div>
                </li>
              ))}
            </ul>
          </aside>

          {/* Document viewer */}
          <section className="rounded-2xl bg-white border border-slate-200 overflow-hidden flex flex-col">
            <div className="px-4 py-2.5 border-b border-slate-200 flex items-center gap-2">
              {["HCMUS_transcript_2025-2026.pdf", "CS162_grade_report.jpg"].map((f, i) => (
                <span key={f} className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 ${i === 0 ? "bg-slate-900 text-white" : "text-slate-600 bg-slate-100"}`}>
                  <DocumentText size={13} /> {f}
                </span>
              ))}
              <span className="ml-auto text-[11px] text-slate-500 flex items-center gap-1"><SearchZoomIn size={13} /> 100%</span>
            </div>
            <div className="flex-1 bg-slate-200 p-6 flex justify-center">
              <div className="w-full max-w-md bg-white shadow-md rounded-sm p-7 text-[11px] text-slate-800 font-serif">
                <div className="text-center border-b-2 border-slate-800 pb-3">
                  <div className="font-bold text-[13px] tracking-wide">VNU-HCM · UNIVERSITY OF SCIENCE</div>
                  <div className="text-[10px] mt-0.5">ACADEMIC TRANSCRIPT · BẢNG ĐIỂM</div>
                </div>
                <div className="mt-3 grid grid-cols-2 gap-y-1 text-[10px]">
                  <span>Student: <b>LAM CHI HAO</b></span>
                  <span>ID: <b>2212xxxx</b></span>
                  <span>Faculty: Information Technology</span>
                  <span>Issued: 05/10/2026</span>
                </div>
                <table className="w-full mt-4 text-[10px] border-collapse">
                  <thead>
                    <tr className="border-y border-slate-700">
                      <th className="text-left py-1">Code</th>
                      <th className="text-left py-1">Course</th>
                      <th className="py-1">Credits</th>
                      <th className="py-1">Grade</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ["CS162", "Data Structures & Algorithms", 4, "9.8"],
                      ["MTH251", "Discrete Mathematics", 4, "9.0"],
                      ["CS161", "Programming Techniques", 4, "9.1"],
                      ["MTH252", "Linear Algebra", 3, "8.4"],
                      ["PHY101", "General Physics", 3, "7.9"],
                    ].map(([c, n, cr, g]) => (
                      <tr key={c as string} className="border-b border-slate-200">
                        <td className="py-1">{c}</td>
                        <td className="py-1">{n}</td>
                        <td className="py-1 text-center">{cr}</td>
                        <td className={`py-1 text-center font-bold ${c === "CS162" || c === "MTH251" ? "bg-yellow-200" : ""}`}>{g}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <div className="mt-4 flex justify-between items-end">
                  <span className="text-[10px]">GPA (4.0 scale): <b>3.82</b></span>
                  <span className="w-16 h-16 rounded-full border-2 border-rose-500/70 text-rose-600/80 text-[8px] font-bold flex items-center justify-center text-center rotate-[-12deg]">
                    OFFICIAL SEAL
                  </span>
                </div>
              </div>
            </div>
          </section>

          {/* Decision panel */}
          <aside className="space-y-4">
            <div className="rounded-2xl bg-white border border-slate-200 p-4">
              <div className="flex items-center gap-3">
                <span className="w-11 h-11 rounded-xl bg-emerald-700 text-white flex items-center justify-center text-sm font-black">HL</span>
                <div>
                  <div className="text-sm font-black text-slate-900 flex items-center gap-1">
                    Hao Lam {approved && <Verify size={14} weight="Filled" className="text-emerald-600" />}
                  </div>
                  <div className="text-[11px] text-slate-500">Submitted Oct 21, 14:05 · waiting 2 h</div>
                </div>
              </div>
              <div className="mt-4 text-[11px] font-bold uppercase tracking-wider text-slate-500">Claims vs. document</div>
              <table className="w-full mt-2 text-xs">
                <thead>
                  <tr className="text-[10px] text-slate-500">
                    <th className="text-left font-bold py-1">Course</th>
                    <th className="font-bold">Claimed</th>
                    <th className="font-bold">On doc</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {CLAIMS.map((c) => (
                    <tr key={c.c} className="border-t border-slate-100">
                      <td className="py-1.5 font-semibold text-slate-800">{c.c}</td>
                      <td className="text-center">{c.claimed}</td>
                      <td className="text-center">{c.doc}</td>
                      <td className="text-right">
                        {c.ok ? <TickCircle size={15} weight="Filled" className="text-emerald-600 inline" /> : <Danger size={15} weight="Filled" className="text-amber-600 inline" />}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="mt-2 text-[11px] text-amber-800 font-semibold">CS201 grade isn&apos;t on this transcript; badge would cover CS162 and MTH251 only.</p>
            </div>

            <div className="rounded-2xl bg-white border border-slate-200 p-4">
              {approved ? (
                <div className="text-center">
                  <span className="mx-auto w-12 h-12 rounded-2xl bg-emerald-600 text-white flex items-center justify-center"><ShieldTick size={24} weight="Filled" /></span>
                  <div className="mt-2 text-sm font-black text-slate-900">Verified</div>
                  <p className="text-[11px] text-slate-500">Approved by Duc Nguyen · just now</p>
                  <button className={`${btn.secondary} mt-3 w-full`}>Next in queue: Tuan Kiet</button>
                </div>
              ) : (
                <>
                  <label className="block">
                    <span className="block text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1">Internal note (optional)</span>
                    <textarea rows={2} className="w-full px-3 py-2 rounded-lg bg-slate-50 border border-slate-300 text-xs" defaultValue="Seal + ID match. CS201 not evidenced." />
                  </label>
                  <div className="mt-3 grid grid-cols-2 gap-2">
                    <Link href="/admin/verification?state=reject" className={btn.secondary}><CloseCircle size={14} /> Reject</Link>
                    <Link href="/admin/verification?state=approved" className={`${btn.primary} bg-emerald-700 hover:bg-emerald-800`}><TickCircle size={14} weight="Filled" /> Approve</Link>
                  </div>
                </>
              )}
            </div>
            <div className="rounded-2xl bg-slate-900 text-white p-4 text-[11px] leading-relaxed flex gap-2">
              <User size={16} className="flex-shrink-0 text-slate-400" />
              Documents are served from private storage via short-lived links and never shown to students.
            </div>
          </aside>
        </div>
      </div>

      {approved && (
        <Toast
          tone="success"
          icon={<Verify size={16} weight="Filled" />}
          title="Hao Lam is now verified"
          body="Badge enabled in search and on his profile. He has been notified."
        />
      )}

      {state === "reject" && (
        <Modal
          tone="danger"
          icon={<CloseCircle size={20} weight="Filled" />}
          title="Reject Hao Lam's verification?"
          footer={
            <>
              <Link href="/admin/verification" className={btn.secondary}>Cancel</Link>
              <button className={btn.danger}>Reject &amp; notify mentor</button>
            </>
          }
        >
          <p>The mentor keeps a browsable profile without a badge and can resubmit. A reason is required and will be shown to them.</p>
          <fieldset className="mt-4">
            <legend className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-2">
              Reason <span className="text-rose-600">*</span>
            </legend>
            <div className="space-y-1.5">
              {["Document unreadable or cropped", "Document appears altered", "Name doesn't match the account", "Claimed grade not on document"].map((r, i) => (
                <label key={r} className={`flex items-center gap-2 px-3 py-2 rounded-lg border text-xs font-semibold cursor-pointer ${i === 0 ? "border-slate-900 bg-slate-50 text-slate-900" : "border-slate-200 text-slate-700"}`}>
                  <input type="radio" name="reason" defaultChecked={i === 0} className="accent-slate-900" /> {r}
                </label>
              ))}
            </div>
          </fieldset>
          <label className="block mt-3">
            <span className="block text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1">
              Message to mentor <span className="text-rose-600">*</span>
            </span>
            <textarea
              rows={3}
              aria-invalid="true"
              className="w-full px-3 py-2 rounded-lg bg-rose-50 border-2 border-rose-400 text-xs"
              placeholder="Explain what to fix before resubmitting"
            />
            <span className="mt-1 flex items-center gap-1 text-[11px] font-bold text-rose-700">
              <Danger size={12} weight="Filled" /> A message is required to reject.
            </span>
          </label>
        </Modal>
      )}

      <StateSwitcher
        current={state}
        states={[
          { id: "main", label: "Main 1 · Review documents" },
          { id: "approved", label: "Main 2 · Approved" },
          { id: "reject", label: "Alt 2a · Reject with reason" },
        ]}
      />
    </div>
  );
}

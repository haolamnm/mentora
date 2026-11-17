const LABELS: Record<string, string> = {
  approved: "Approved",
  verified: "Verified",
  pending: "Pending review",
  rejected: "Rejected",
  unverified: "Not verified",
};

const TONES: Record<string, string> = {
  approved: "border-emerald-200 bg-emerald-50 text-emerald-800",
  verified: "border-emerald-200 bg-emerald-50 text-emerald-800",
  pending: "border-amber-200 bg-amber-50 text-amber-800",
  rejected: "border-rose-200 bg-rose-50 text-rose-800",
  unverified: "border-slate-200 bg-slate-50 text-slate-600",
};

export default function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-semibold tracking-[0.08em] uppercase ${
        TONES[status] ?? TONES.unverified
      }`}
    >
      {LABELS[status] ?? status}
    </span>
  );
}

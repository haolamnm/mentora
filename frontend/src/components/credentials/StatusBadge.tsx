const LABELS: Record<string, string> = {
  approved: "Approved",
  verified: "Verified",
  pending: "Pending review",
  rejected: "Rejected",
  unverified: "Not verified",
};

const TONES: Record<string, string> = {
  approved: "border-[#1E6B45] bg-[#E3F2E8] text-[#1E6B45]",
  verified: "border-[#1E6B45] bg-[#E3F2E8] text-[#1E6B45]",
  pending: "border-[#18223B] bg-[#FFE45C] text-[#18223B]",
  rejected: "border-[#B8322A] bg-[#FDECEA] text-[#B8322A]",
  unverified: "border-[#C5CEDF] bg-[#EEF1F7] text-[#5B6680]",
};

export default function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`inline-flex items-center rounded-[4px] border-[1.5px] px-2.5 py-0.5 text-xs font-bold leading-tight ${
        TONES[status] ?? TONES.unverified
      }`}
    >
      {LABELS[status] ?? status}
    </span>
  );
}

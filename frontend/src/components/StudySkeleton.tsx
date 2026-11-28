/**
 * Shaped Study-Desk skeleton placeholders so loading screens hold their geometry
 * instead of jumping from a single "Loading..." line.
 */
type StudySkeletonProps = {
  variant?: "list" | "stats" | "split";
  rows?: number;
  label?: string;
};

export default function StudySkeleton({
  variant = "list",
  rows = 3,
  label = "Loading content…",
}: StudySkeletonProps) {
  return (
    <div aria-busy="true" className="space-y-4 overflow-hidden">
      <span className="sr-only">{label}</span>
      <div className="space-y-2.5">
        <div className="study-skeleton h-8 w-2/5 max-w-[220px]" />
        <div className="study-skeleton h-4 w-3/4 max-w-[360px]" />
      </div>

      {variant === "stats" && (
        <div className="grid gap-0 overflow-hidden rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white sm:grid-cols-3">
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              className="space-y-2 border-b border-[#DCE2EE] p-5 last:border-b-0 sm:border-r sm:border-b-0 sm:last:border-r-0"
            >
              <div className="study-skeleton h-8 w-16" />
              <div className="study-skeleton h-3.5 w-32 max-w-full" />
            </div>
          ))}
        </div>
      )}

      {variant === "split" ? (
        <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
          <div className="min-w-0 space-y-3">
            {Array.from({ length: rows }, (_, i) => (
              <div
                key={i}
                className="rounded-[4px] border border-[#DCE2EE] bg-white p-4 space-y-2.5"
              >
                <div className="study-skeleton h-4 w-24" />
                <div className="study-skeleton h-5 w-2/3" />
                <div className="study-skeleton h-3.5 w-1/2" />
              </div>
            ))}
          </div>
          <div className="min-w-0 rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5 space-y-3 h-fit">
            <div className="study-skeleton h-5 w-36 max-w-full" />
            <div className="study-skeleton h-9 w-full" />
            <div className="study-skeleton h-20 w-full" />
            <div className="study-skeleton h-10 w-full" />
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          {Array.from({ length: rows }, (_, i) => (
            <div
              key={i}
              className="rounded-[4px] border border-[#DCE2EE] bg-white p-4 flex items-center justify-between gap-4"
            >
              <div className="flex items-center gap-3.5 min-w-0 flex-1">
                <div className="study-skeleton h-11 w-11 shrink-0 rounded-full" />
                <div className="space-y-2 min-w-0 flex-1">
                  <div className="study-skeleton h-4 w-3/5" />
                  <div className="study-skeleton h-3.5 w-4/5" />
                </div>
              </div>
              <div className="hidden sm:block study-skeleton h-9 w-24 shrink-0" />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

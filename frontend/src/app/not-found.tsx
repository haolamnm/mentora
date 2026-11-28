import Image from "next/image";
import Link from "next/link";
import { grotesk } from "@/lib/fonts";

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

export default function NotFound() {
  return (
    <div
      className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas flex items-center justify-center px-4 py-12 text-[#18223B]`}
    >
      <section className="relative w-full max-w-[540px] rounded-[4px] border-[1.5px] border-[#18223B] bg-white p-7 sm:p-9 shadow-[6px_6px_0_#2346D5]">
        <span className="inline-block rounded-[4px] border border-[#18223B] bg-[#FFE45C] px-2.5 py-0.5 text-xs font-bold tabular-nums">
          404
        </span>
        <div className="mt-4 flex items-start gap-4">
          <Image
            src="/meowtor-avatar.svg"
            alt="Meowtor looking for the page"
            width={56}
            height={56}
            className="shrink-0 rounded-[6px] border-[1.5px] border-[#18223B] bg-[#FFE45C]"
          />
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-[-0.03em] leading-tight">
              Page not found
            </h1>
            <p className="mt-2 text-sm sm:text-[15px] text-[#5B6680] leading-relaxed">
              This page isn&rsquo;t on the study desk. Check the link, or head back to find a mentor or open your sessions.
            </p>
          </div>
        </div>

        <div className="mt-6 flex flex-wrap gap-3">
          <Link
            href="/discover"
            className={`inline-flex items-center justify-center rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] px-4 py-2.5 text-sm font-bold text-white transition-colors duration-150 hover:bg-[#1A35A6] active:translate-y-px ${focus}`}
          >
            Find a mentor
          </Link>
          <Link
            href="/"
            className={`inline-flex items-center justify-center rounded-[5px] border-[1.5px] border-[#18223B] bg-white px-4 py-2.5 text-sm font-bold text-[#18223B] transition-colors duration-150 hover:bg-[#EEF1F7] active:translate-y-px ${focus}`}
          >
            Back home
          </Link>
        </div>
      </section>
    </div>
  );
}

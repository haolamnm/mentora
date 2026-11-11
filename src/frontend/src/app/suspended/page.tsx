import Image from "next/image";
import Link from "next/link";
import type { Metadata } from "next";
import { Sms } from "reicon-react";
import { AuthFrame } from "@/components/Brand";
import { getAuthConfig } from "@/lib/auth";

export const metadata: Metadata = { title: "Account under review | Mentora" };

export default async function SuspendedPage() {
  const { dispute_url: disputeUrl } = await getAuthConfig();

  return (
    <AuthFrame>
      <div className="bg-white border border-slate-200 rounded-2xl shadow-2xs p-6 sm:p-8 text-center">
        <div className="mx-auto w-24 h-24 rounded-3xl border border-amber-300 bg-amber-50 overflow-hidden">
          <Image src="/meowtor.svg" alt="Meowtor, the Mentora cat" width={96} height={96} priority />
        </div>
        <h1 className="mt-5 text-2xl font-black tracking-tight">Account under review</h1>
        <p className="mt-2 text-sm text-slate-600">
          Your Mentora account has been paused while our team takes a look. This usually
          happens after a report or an automated safety check, and it doesn&apos;t mean
          you&apos;ve done anything wrong.
        </p>
        <p className="mt-2 text-sm text-slate-600">
          If you think this is a mistake, tell us and a real person will get back to you.
        </p>

        {disputeUrl && (
          <a
            href={disputeUrl}
            className="mt-6 inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-sm font-bold"
          >
            <Sms size={18} />
            Contact the review team
          </a>
        )}
        <div className="mt-4">
          <Link href="/login" className="text-xs font-semibold text-slate-500 hover:text-slate-900 underline">
            Sign in with a different account
          </Link>
        </div>
      </div>
    </AuthFrame>
  );
}

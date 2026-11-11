import Link from "next/link";
import type { Metadata } from "next";
import { Lock } from "reicon-react";
import { AuthFrame } from "@/components/Brand";

export const metadata: Metadata = { title: "No access | Mentora" };

export default function ForbiddenPage() {
  return (
    <AuthFrame>
      <div className="bg-white border border-slate-200 rounded-2xl shadow-2xs p-6 sm:p-8 text-center">
        <div className="mx-auto w-14 h-14 rounded-2xl bg-red-50 border border-red-200 flex items-center justify-center text-red-600">
          <Lock size={28} />
        </div>
        <h1 className="mt-4 text-xl font-black tracking-tight">You don&apos;t have access to this area</h1>
        <p className="mt-2 text-sm text-slate-600">
          This part of Mentora belongs to a different role. Head back to your own dashboard.
        </p>
        <Link
          href="/"
          className="mt-6 inline-flex px-5 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-sm font-bold"
        >
          Go to my dashboard
        </Link>
      </div>
    </AuthFrame>
  );
}

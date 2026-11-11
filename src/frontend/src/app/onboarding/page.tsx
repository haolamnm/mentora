import Image from "next/image";
import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { AuthFrame } from "@/components/Brand";
import OnboardingForm from "@/components/OnboardingForm";
import { getMe, homeFor } from "@/lib/auth";
import { loginUrl, safeNext } from "@/lib/routes";

export const metadata: Metadata = { title: "Set up your account | Mentora" };

type Props = { searchParams: Promise<{ next?: string }> };

export default async function OnboardingPage({ searchParams }: Props) {
  const next = safeNext((await searchParams).next);
  const me = await getMe();
  if (me.kind === "suspended") redirect("/suspended");
  if (me.kind === "anonymous") redirect(loginUrl("/onboarding"));
  const { user } = me;
  if (user.status !== "pending") redirect(safeNext(next, user.role) ?? homeFor(user));

  return (
    <AuthFrame>
      <div className="bg-white border border-slate-200 rounded-2xl shadow-2xs p-6 sm:p-8">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl border border-amber-300 bg-amber-50 overflow-hidden flex-shrink-0">
            <Image src="/meowtor-avatar.svg" alt="" width={56} height={56} />
          </div>
          <div>
            <p className="text-xs font-bold text-amber-700">Step 1 of 1</p>
            <h1 className="text-xl font-black tracking-tight">
              Nice to meet you, {user.full_name.split(" ")[0]}!
            </h1>
            <p className="text-sm text-slate-500">Tell us how you&apos;ll use Mentora.</p>
          </div>
        </div>
        <OnboardingForm defaultName={user.full_name} next={next} />
        <p className="mt-4 text-[11px] text-slate-400">
          Signed in as {user.email}. Admin access is granted by the Mentora team, not here.
        </p>
      </div>
    </AuthFrame>
  );
}

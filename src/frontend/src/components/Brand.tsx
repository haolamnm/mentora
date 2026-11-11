import Image from "next/image";
import Link from "next/link";

export function Brand({ href = "/" }: { href?: string }) {
  return (
    <Link href={href} className="flex items-center gap-2.5 group">
      <div className="relative w-8 h-8 rounded-lg overflow-hidden border border-amber-400 bg-amber-50 flex items-center justify-center flex-shrink-0">
        <Image src="/meowtor-avatar.svg" alt="Meowtor mascot" width={32} height={32} />
      </div>
      <span className="font-black text-lg tracking-tight text-slate-900 group-hover:text-amber-600 transition-colors">
        Mentora
      </span>
    </Link>
  );
}

/** Centered card layout used by the public auth pages. */
export function AuthFrame({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex-1 flex flex-col">
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center">
          <Brand />
        </div>
      </header>
      <main className="flex-1 flex items-start sm:items-center justify-center px-4 py-10">
        <div className="w-full max-w-lg">{children}</div>
      </main>
    </div>
  );
}

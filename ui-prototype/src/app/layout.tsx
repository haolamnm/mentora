import type { Metadata } from "next";
import { Suspense } from "react";
import { Inter, JetBrains_Mono } from "next/font/google";
import Navbar from "@/components/Navbar";
import MeowtorCopilot from "@/components/MeowtorCopilot";
import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

const jetbrainsMono = JetBrains_Mono({
  variable: "--font-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Mentora | Open Academic Mentorship Network",
  description: "Next-gen peer academic tutoring with Meowtor AI copilot and mutual compatibility matching.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={`${inter.variable} ${jetbrainsMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col font-sans bg-slate-50 text-slate-900 selection:bg-amber-300 selection:text-slate-950">
        {/* Navbar reads ?as= / ?state= to pick the role view, so it also sits below a Suspense boundary. */}
        <Suspense fallback={<div className="h-16 bg-white border-b border-slate-200" />}>
          <Navbar />
        </Suspense>
        <main className="flex-1 pb-16 md:pb-0">
          {/* Pages read `?state=` via useSearchParams, so they render below a Suspense boundary. */}
          <Suspense fallback={<div className="min-h-[60vh]" aria-busy="true" />}>{children}</Suspense>
        </main>
        <MeowtorCopilot />
      </body>
    </html>
  );
}

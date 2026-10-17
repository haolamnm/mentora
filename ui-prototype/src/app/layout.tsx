import type { Metadata } from "next";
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
        <Navbar />
        <main className="flex-1">{children}</main>
        <MeowtorCopilot />
      </body>
    </html>
  );
}

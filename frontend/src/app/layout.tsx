import type { Metadata } from "next";
import { JetBrains_Mono } from "next/font/google";
import Navbar from "@/components/Navbar";
import { grotesk } from "@/lib/fonts";
import "./globals.css";

const jetbrainsMono = JetBrains_Mono({
  variable: "--font-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Mentora",
  description: "Say what you are stuck on and meet a peer mentor who has been there.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={`${grotesk.variable} ${jetbrainsMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col font-sans study-canvas text-[#18223B] selection:bg-[#FFE45C] selection:text-[#18223B]">
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-[5px] focus:border-[1.5px] focus:border-[#18223B] focus:bg-[#FFE45C] focus:px-3.5 focus:py-2 focus:text-sm focus:font-bold focus:text-[#18223B] focus:shadow-[3px_3px_0_#2346D5] focus:outline focus:outline-[3px] focus:outline-offset-2 focus:outline-[#2346D5]"
        >
          Skip to content
        </a>
        <Navbar />
        <main id="main-content" className="flex-1">{children}</main>
      </body>
    </html>
  );
}

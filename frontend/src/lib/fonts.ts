import { Be_Vietnam_Pro } from "next/font/google";

/** Single typeface for connected screens. Designed in Vietnam, full Vietnamese diacritics for student names. */
export const grotesk = Be_Vietnam_Pro({
  variable: "--font-grotesk",
  subsets: ["latin", "latin-ext", "vietnamese"],
  weight: ["400", "500", "600", "700", "800"],
  display: "swap",
});

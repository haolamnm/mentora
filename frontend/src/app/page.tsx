import { redirect } from "next/navigation";

// The home page used to be the PA1 prototype feed: fixture data ("94% match", fake downloads)
// that looked live. The connected app starts at mentor search, which sends signed-out
// visitors to /login. The old feed stays in git history (see commit before this change).
export default function Home() {
  redirect("/discover");
}

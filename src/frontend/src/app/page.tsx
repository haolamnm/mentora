import { redirect } from "next/navigation";
import { getMe, homeFor } from "@/lib/auth";

// Entry point: send everyone to the right place for their session state.
export default async function Home() {
  const me = await getMe();
  if (me.kind === "ok") redirect(homeFor(me.user));
  if (me.kind === "suspended") redirect("/suspended");
  redirect("/login");
}

// Next.js 16 Proxy (formerly Middleware). Optimistic check only: no session
// cookie on a protected route -> /login?next=<original path>. It never trusts
// or decodes the JWT; real authorization happens server-side in each page via
// requireRole() -> FastAPI /api/auth/me.

import { NextResponse, type NextRequest } from "next/server";
import { SESSION_COOKIE } from "@/lib/routes";

export function proxy(request: NextRequest) {
  if (request.cookies.has(SESSION_COOKIE)) return NextResponse.next();

  const { pathname, search } = request.nextUrl;
  const url = request.nextUrl.clone();
  url.pathname = "/login";
  url.search = `?next=${encodeURIComponent(pathname + search)}`;
  return NextResponse.redirect(url);
}

export const config = {
  matcher: ["/mentee/:path*", "/mentor/:path*", "/admin/:path*", "/onboarding"],
};

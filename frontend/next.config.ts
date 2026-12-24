import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // UC-07 accepts 50 MB files; the default 10 MB cuts the proxied upload short.
  experimental: { proxyClientMaxBodySize: "52mb" },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${process.env.API_ORIGIN || "http://127.0.0.1:8039"}/api/:path*` }];
  },
};
export default nextConfig;

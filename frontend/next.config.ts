import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  experimental: {
    // UC-07 accepts 50 MB files; the default 10 MB cuts the proxied upload short.
    proxyClientMaxBodySize: "52mb",
    // The API waits up to 45 s for the AI provider; the default 30 s turned that into a bare 500.
    proxyTimeout: 60_000,
  },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${process.env.API_ORIGIN || "http://127.0.0.1:8039"}/api/:path*` }];
  },
};
export default nextConfig;

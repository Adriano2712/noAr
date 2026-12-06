import type { NextConfig } from "next";

// Headers de segurança em todas as rotas (ADR 0012). Uma CSP completa ficou
// de fora de propósito: o Next injeta scripts inline e exigiria nonce por
// requisição; aqui a CSP só impede o site de ser embutido em iframe
// (clickjacking). O HSTS a Vercel já envia sozinha.
export const securityHeaders = [
  { key: "Content-Security-Policy", value: "frame-ancestors 'none'" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
];

const nextConfig: NextConfig = {
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
  /* config options here */
  // Every page here is "use client" + runtime auth + runtime API calls, so
  // there is no static content for Cache Components / PPR to help with --
  // only friction (it blocked the build on any dynamic route segment, e.g.
  // app/dashboard/monitors/[id]).
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;

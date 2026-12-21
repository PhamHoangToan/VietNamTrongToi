import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  // STATIC_EXPORT=1 npm run build -> thư mục out/ (host tĩnh, ví dụ cPanel); mặc định build thường cho Vercel.
  ...(process.env.STATIC_EXPORT ? { output: "export" as const, trailingSlash: true } : {}),
  cacheComponents: !process.env.STATIC_EXPORT, // chưa dùng chung được với output: export
  partialPrefetching: !process.env.STATIC_EXPORT,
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

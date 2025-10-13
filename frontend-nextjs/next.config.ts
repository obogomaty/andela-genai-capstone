import type { NextConfig } from "next";
import WithBundleAnalyzer from '@next/bundle-analyzer';

const nextConfig: NextConfig = {
    /* config options here */
    async redirects() {
        return [
            {
                source: "/",
                destination: "/auth/login",
                permanent: true,
            },
            {
                source: "/auth",
                destination: "/auth/login",
                permanent: true,
            },
        ];
    },
    experimental: {
        serverActions: {
          allowedOrigins: [
            'localhost:3000',
            'localhost:9000',
            '*.github.dev',
            '100.26.183.239'
          ]
        },
    },
    typescript: {
        ignoreBuildErrors: true,
    },
};

const withBundleAnalyzer = WithBundleAnalyzer({
  enabled: process.env.ANALYZE === 'true',
});

export default withBundleAnalyzer(nextConfig);

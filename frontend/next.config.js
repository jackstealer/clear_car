/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  // Do not pick up a lockfile from a folder above this one
  outputFileTracingRoot: __dirname,
  turbopack: { root: __dirname },
  poweredByHeader: false,
  async rewrites() {
    return [{ source: '/configurator', destination: '/configurator/index.html' }];
  },
  async headers() {
    return [
      {
        // Asked for with a version number, see ART_VERSION in components/stage/renderer.ts
        source: '/stage/:file*',
        headers: [{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }],
      },
      {
        source: '/:path*',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
        ],
      },
    ];
  },
};

module.exports = nextConfig;

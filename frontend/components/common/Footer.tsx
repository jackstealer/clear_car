'use client';

import Link from 'next/link';

export default function Footer() {
  return (
    <footer className="border-t border-clearcar-border bg-clearcar-bg">
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Logo & Description */}
          <div className="col-span-1 md:col-span-2">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-8 h-8 bg-clearcar-blue rounded flex items-center justify-center font-display font-bold text-sm">
                CC
              </div>
              <span className="font-display text-lg font-bold tracking-tight">
                CLEAR CAR
              </span>
            </div>
            <p className="text-sm text-clearcar-muted max-w-md">
              AI-powered used car intelligence platform for India. Vehicle history, damage detection, price analysis, and negotiation assistance.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="font-mono text-xs uppercase tracking-wider text-white mb-4">
              Quick Links
            </h3>
            <div className="flex flex-col gap-2">
              <Link href="/" className="text-sm text-clearcar-muted hover:text-clearcar-blue transition-colors">
                Home
              </Link>
              <Link href="/check" className="text-sm text-clearcar-muted hover:text-clearcar-blue transition-colors">
                Check Vehicle
              </Link>
              <Link href="/#how-it-works" className="text-sm text-clearcar-muted hover:text-clearcar-blue transition-colors">
                How It Works
              </Link>
            </div>
          </div>

          {/* Contact */}
          <div>
            <h3 className="font-mono text-xs uppercase tracking-wider text-white mb-4">
              Support
            </h3>
            <div className="flex flex-col gap-2">
              <a href="mailto:support@clearcar.in" className="text-sm text-clearcar-muted hover:text-clearcar-blue transition-colors">
                support@clearcar.in
              </a>
              <p className="text-sm text-clearcar-muted">
                Mumbai, India
              </p>
            </div>
          </div>
        </div>

        {/* Bottom bar */}
        <div className="pt-8 border-t border-clearcar-border flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-xs text-clearcar-muted font-mono">
            Powered by AI • Built for India
          </p>
          <p className="text-xs text-clearcar-muted">
            © {new Date().getFullYear()} ClearCar. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
}

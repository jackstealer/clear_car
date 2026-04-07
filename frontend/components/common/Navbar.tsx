'use client';

import Link from 'next/link';
import { useState } from 'react';
import { Menu, X } from 'lucide-react';
import StatusPill from './StatusPill';

export default function Navbar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-clearcar-bg/80 backdrop-blur-md border-b border-clearcar-border">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-3 group">
            <div className="w-8 h-8 bg-clearcar-blue rounded flex items-center justify-center font-display font-bold text-sm">
              CC
            </div>
            <span className="font-display text-lg font-bold tracking-tight group-hover:text-clearcar-blue transition-colors">
              CLEAR CAR
            </span>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center gap-8">
            <Link
              href="/"
              className="text-sm font-mono uppercase tracking-wider text-clearcar-muted hover:text-white transition-colors"
            >
              Home
            </Link>
            <Link
              href="/check"
              className="text-sm font-mono uppercase tracking-wider text-clearcar-muted hover:text-white transition-colors"
            >
              Check
            </Link>
            <Link
              href="/#how-it-works"
              className="text-sm font-mono uppercase tracking-wider text-clearcar-muted hover:text-white transition-colors"
            >
              How It Works
            </Link>
          </div>

          {/* Right side */}
          <div className="hidden md:flex items-center gap-4">
            <StatusPill status="System Online" color="green" className="text-[10px]" />
            <Link
              href="/check"
              className="px-6 py-2 bg-clearcar-blue text-white rounded-lg font-mono text-sm uppercase tracking-wider hover:shadow-[0_0_30px_rgba(0,102,255,0.4)] transition-all"
            >
              Get Free Report →
            </Link>
          </div>

          {/* Mobile menu button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 text-clearcar-muted hover:text-white"
          >
            {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>

        {/* Mobile menu */}
        {mobileMenuOpen && (
          <div className="md:hidden py-4 border-t border-clearcar-border">
            <div className="flex flex-col gap-4">
              <Link
                href="/"
                onClick={() => setMobileMenuOpen(false)}
                className="text-sm font-mono uppercase tracking-wider text-clearcar-muted hover:text-white transition-colors"
              >
                Home
              </Link>
              <Link
                href="/check"
                onClick={() => setMobileMenuOpen(false)}
                className="text-sm font-mono uppercase tracking-wider text-clearcar-muted hover:text-white transition-colors"
              >
                Check
              </Link>
              <Link
                href="/#how-it-works"
                onClick={() => setMobileMenuOpen(false)}
                className="text-sm font-mono uppercase tracking-wider text-clearcar-muted hover:text-white transition-colors"
              >
                How It Works
              </Link>
              <Link
                href="/check"
                onClick={() => setMobileMenuOpen(false)}
                className="px-6 py-2 bg-clearcar-blue text-white rounded-lg font-mono text-sm uppercase tracking-wider text-center"
              >
                Get Free Report →
              </Link>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}

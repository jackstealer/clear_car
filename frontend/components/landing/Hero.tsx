'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import HudLabel from '../common/HudLabel';
import AnimatedCounter from '../common/AnimatedCounter';
import GlassCard from '../common/GlassCard';
import { useClearCarStore } from '@/lib/store';
import { formatVehicleNumber, isValidVehicleNumber } from '@/lib/utils';

export default function Hero() {
  const [input, setInput] = useState('');
  const router = useRouter();
  const { setVehicleNumber, setInputMode } = useClearCarStore();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = input.replace(/\s/g, '');
    
    if (isValidVehicleNumber(cleaned)) {
      setVehicleNumber(cleaned);
      setInputMode('vehicle');
      router.push('/check');
    } else if (cleaned.startsWith('http')) {
      setInputMode('url');
      router.push('/check');
    }
  };

  // Generate 30 particles with random positions
  const particles = Array.from({ length: 30 }, (_, i) => ({
    id: i,
    top: `${Math.random() * 100}%`,
    left: `${Math.random() * 100}%`,
    duration: `${3 + Math.random() * 5}s`,
    delay: `${Math.random() * 5}s`,
  }));

  return (
    <section className="relative min-h-screen flex items-center pt-16 overflow-hidden">
      {/* Background layers */}
      <div className="absolute inset-0 bg-clearcar-bg" />
      <div className="absolute inset-0 radial-gradient-blue" />
      
      {/* Particles */}
      {particles.map((particle) => (
        <span
          key={particle.id}
          className="particle"
          style={{
            top: particle.top,
            left: particle.left,
            '--duration': particle.duration,
            '--delay': particle.delay,
          } as React.CSSProperties}
        />
      ))}
      
      {/* Scanlines */}
      <div className="absolute inset-0 scanlines" />

      <div className="container mx-auto px-4 relative z-10">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Left column - Text content */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <HudLabel section="INTELLIGENCE_v1.0" />

            {/* Main headline */}
            <div className="mb-6">
              <motion.h1
                className="font-display text-5xl md:text-7xl font-bold leading-tight"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.2 }}
              >
                <motion.span
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 }}
                  className="block"
                >
                  Know Before
                </motion.span>
                <motion.span
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 }}
                  className="block"
                >
                  You Buy<span className="text-clearcar-blue">.</span>
                </motion.span>
              </motion.h1>
            </div>

            {/* Subheadline */}
            <motion.p
              className="text-lg text-clearcar-muted mb-8 max-w-xl"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.7 }}
            >
              Vehicle history • AI damage scan • Price check • Negotiation script. All in 60 seconds.
            </motion.p>

            {/* Stats row */}
            <motion.div
              className="flex items-center gap-6 mb-8 text-sm"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.9 }}
            >
              <div>
                <span className="text-clearcar-blue font-mono font-bold">
                  <AnimatedCounter end={50000} suffix="+" />
                </span>
                <span className="text-clearcar-muted ml-2">Reports</span>
              </div>
              <span className="text-clearcar-border">|</span>
              <div>
                <span className="text-clearcar-blue font-mono font-bold">RTO Verified</span>
              </div>
              <span className="text-clearcar-border">|</span>
              <div>
                <span className="text-clearcar-blue font-mono font-bold">AI Powered</span>
              </div>
            </motion.div>

            {/* Input form */}
            <motion.form
              onSubmit={handleSubmit}
              className="space-y-4"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 1.1 }}
            >
              <div className="flex flex-col sm:flex-row gap-3">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(formatVehicleNumber(e.target.value))}
                  placeholder="MH02AB1234 or paste Cars24/OLX URL"
                  className="flex-1 px-6 py-4 bg-clearcar-card border border-clearcar-border rounded-lg text-white placeholder:text-clearcar-muted glow-input font-mono"
                />
                <button
                  type="submit"
                  className="px-8 py-4 bg-clearcar-blue text-white rounded-lg font-mono text-sm uppercase tracking-wider hover:shadow-[0_0_30px_rgba(0,102,255,0.4)] transition-all whitespace-nowrap"
                >
                  Scan Vehicle →
                </button>
              </div>
              <p className="text-xs text-clearcar-muted">
                No signup required • Free report in 60 seconds
              </p>
            </motion.form>
          </motion.div>

          {/* Right column - Floating dashboard preview (desktop only) */}
          <motion.div
            className="hidden lg:block"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 1.3, duration: 0.6 }}
          >
            <GlassCard withBrackets className="animate-float">
              <div className="space-y-6">
                {/* Trust score */}
                <div className="text-center">
                  <div className="text-6xl font-display font-bold text-clearcar-success mb-2">
                    B+
                  </div>
                  <div className="text-sm font-mono text-clearcar-muted uppercase tracking-wider">
                    Trust Score: 78/100
                  </div>
                </div>

                {/* Score pills */}
                <div className="grid grid-cols-2 gap-3">
                  {[
                    { label: 'History', score: 85 },
                    { label: 'Condition', score: 72 },
                    { label: 'Price', score: 91 },
                    { label: 'Reliability', score: 68 },
                  ].map((item) => (
                    <div
                      key={item.label}
                      className="bg-clearcar-blue-dim rounded-lg p-3 text-center"
                    >
                      <div className="text-xs text-clearcar-muted mb-1">{item.label}</div>
                      <div className="text-lg font-mono font-bold text-clearcar-blue">
                        {item.score}
                      </div>
                    </div>
                  ))}
                </div>

                {/* Status */}
                <div className="flex items-center justify-center gap-2 pt-4 border-t border-clearcar-border">
                  <span className="w-2 h-2 rounded-full bg-clearcar-success animate-pulse-dot" />
                  <span className="text-xs font-mono uppercase tracking-wider text-clearcar-success">
                    Analysis Complete
                  </span>
                </div>

                {/* Data rows */}
                <div className="space-y-2 text-sm font-mono">
                  <div className="flex justify-between">
                    <span className="text-clearcar-muted">Owner Count:</span>
                    <span className="text-white">2</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-clearcar-muted">Challans:</span>
                    <span className="text-white">₹1,200</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-clearcar-muted">Fair Price:</span>
                    <span className="text-clearcar-blue">₹5.2L</span>
                  </div>
                </div>
              </div>
            </GlassCard>
          </motion.div>
        </div>
      </div>
    </section>
  );
}

'use client';

import { ReactNode } from 'react';
import { cn } from '@/lib/utils';

interface GlassCardProps {
  children: ReactNode;
  className?: string;
  withBrackets?: boolean;
  hover?: boolean;
}

export default function GlassCard({ 
  children, 
  className = '', 
  withBrackets = false,
  hover = false 
}: GlassCardProps) {
  return (
    <div
      className={cn(
        'glass-card rounded-xl p-6',
        withBrackets && 'bracket-card',
        hover && 'hover-glow cursor-pointer',
        className
      )}
    >
      {children}
    </div>
  );
}

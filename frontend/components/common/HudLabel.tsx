'use client';

interface HudLabelProps {
  section: string;
  className?: string;
}

export default function HudLabel({ section, className = '' }: HudLabelProps) {
  return (
    <div className={`flex items-center gap-2 hud-label text-clearcar-muted mb-4 ${className}`}>
      <span className="w-1.5 h-1.5 rounded-full bg-clearcar-blue animate-pulse-dot" />
      <span>CLEARCAR // {section}</span>
    </div>
  );
}

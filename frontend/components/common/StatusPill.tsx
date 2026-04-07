'use client';

interface StatusPillProps {
  status: string;
  color?: 'blue' | 'green' | 'yellow' | 'red';
  className?: string;
}

export default function StatusPill({ status, color = 'blue', className = '' }: StatusPillProps) {
  const colorClasses = {
    blue: 'text-clearcar-blue',
    green: 'text-clearcar-success',
    yellow: 'text-clearcar-warning',
    red: 'text-clearcar-danger',
  };

  const dotColorClasses = {
    blue: 'bg-clearcar-blue',
    green: 'bg-clearcar-success',
    yellow: 'bg-clearcar-warning',
    red: 'bg-clearcar-danger',
  };

  return (
    <div className={`inline-flex items-center gap-2 ${className}`}>
      <span className={`w-2 h-2 rounded-full ${dotColorClasses[color]} status-dot`} />
      <span className={`text-xs font-mono uppercase tracking-wider ${colorClasses[color]}`}>
        {status}
      </span>
    </div>
  );
}

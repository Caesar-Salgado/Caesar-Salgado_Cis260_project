interface SeverityBadgeProps {
  severity: string;
}

const COLORS: Record<string, string> = {
  critical: 'bg-red-500/20 text-red-300 border-red-500/40',
  high: 'bg-orange-500/20 text-orange-300 border-orange-500/40',
  medium: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
  low: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
  info: 'bg-slate-500/20 text-slate-300 border-slate-500/40',
};

export function SeverityBadge({ severity }: SeverityBadgeProps) {
  const key = severity?.toLowerCase() || 'info';
  const style = COLORS[key] || COLORS.info;

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wider border ${style}`}
    >
      {key}
    </span>
  );
}

import { cn } from '@/lib/utils'

const colors: Record<string, string> = {
  default: 'bg-white/10 text-slate-300',
  accent: 'bg-accent-500/20 text-accent-400 border border-accent-500/30',
  violet: 'bg-violet-500/20 text-violet-400 border border-violet-500/30',
  success: 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30',
  warning: 'bg-amber-500/20 text-amber-400 border border-amber-500/30',
  danger: 'bg-red-500/20 text-red-400 border border-red-500/30',
}

export function Badge({
  children,
  variant = 'default',
  className,
}: {
  children: React.ReactNode
  variant?: keyof typeof colors
  className?: string
}) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-lg px-2.5 py-0.5 text-xs font-medium capitalize',
        colors[variant],
        className,
      )}
    >
      {children}
    </span>
  )
}

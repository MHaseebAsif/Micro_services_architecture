import { forwardRef, type ButtonHTMLAttributes } from 'react'
import { motion, type HTMLMotionProps } from 'framer-motion'
import { Loader2 } from 'lucide-react'
import { cn } from '@/lib/utils'

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'outline'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  loading?: boolean
  asMotion?: boolean
}

const variants: Record<Variant, string> = {
  primary:
    'bg-gradient-to-r from-accent-500 to-violet-500 text-white hover:from-accent-400 hover:to-violet-400 shadow-lg shadow-accent-500/20',
  secondary: 'glass text-white hover:bg-white/10',
  ghost: 'text-slate-300 hover:bg-white/5 hover:text-white',
  danger: 'bg-red-500/20 text-red-300 border border-red-500/30 hover:bg-red-500/30',
  outline: 'border border-white/20 text-slate-200 hover:border-accent-400/50 hover:text-accent-400',
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', loading, disabled, children, asMotion, ...props }, ref) => {
    const classes = cn(
      'inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-medium transition-all duration-200 disabled:opacity-50 disabled:pointer-events-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-400/50',
      variants[variant],
      className,
    )

    if (asMotion) {
      const { onDrag, onDragStart, onDragEnd, ...motionProps } = props as HTMLMotionProps<'button'>
      return (
        <motion.button
          ref={ref}
          whileHover={{ scale: disabled ? 1 : 1.02 }}
          whileTap={{ scale: disabled ? 1 : 0.98 }}
          className={classes}
          disabled={disabled || loading}
          {...motionProps}
        >
          {loading && <Loader2 className="h-4 w-4 animate-spin" />}
          {children}
        </motion.button>
      )
    }

    return (
      <button ref={ref} className={classes} disabled={disabled || loading} {...props}>
        {loading && <Loader2 className="h-4 w-4 animate-spin" />}
        {children}
      </button>
    )
  },
)
Button.displayName = 'Button'

import { forwardRef } from 'react'
import { Loader2 } from 'lucide-react'
import { cn } from '../../lib/utils'

const Button = forwardRef(({ 
  className, 
  variant = 'primary', 
  size = 'md', 
  isLoading = false, 
  children, 
  disabled, 
  type = 'button',
  ...props 
}, ref) => {
  
  const variants = {
    primary: 'bg-primary text-primary-foreground hover:bg-primary/90 shadow-lg shadow-primary/25 border-transparent hover:-translate-y-0.5',
    secondary: 'bg-secondary text-secondary-foreground hover:bg-secondary/80 shadow-sm border-transparent',
    accent: 'bg-accent text-accent-foreground hover:bg-accent/80 shadow-sm border-transparent',
    ghost: 'bg-transparent text-muted-foreground hover:bg-accent hover:text-accent-foreground border-transparent shadow-none',
    danger: 'bg-destructive text-destructive-foreground hover:bg-destructive/90 shadow-lg shadow-destructive/25 border-transparent',
    outline: 'bg-transparent border border-input hover:bg-accent hover:text-accent-foreground',
    glow: 'bg-background/50 backdrop-blur-xl border border-primary/50 text-primary shadow-[0_0_20px_rgba(99,102,241,0.3)] hover:shadow-[0_0_30px_rgba(99,102,241,0.5)] hover:bg-primary/10 transition-all duration-300',
    gradient: 'bg-gradient-to-r from-primary to-purple-600 text-primary-foreground hover:opacity-90 shadow-lg border-transparent'
  }

  const sizes = {
    sm: 'h-9 px-3 text-xs rounded-lg',
    md: 'h-11 px-6 text-sm rounded-xl',
    lg: 'h-14 px-8 text-base rounded-2xl',
    icon: 'h-11 w-11 p-0 rounded-xl flex items-center justify-center'
  }

  return (
    <button
      ref={ref}
      type={type}
      disabled={disabled || isLoading}
      className={cn(
        'inline-flex items-center justify-center font-semibold transition-all duration-200 border focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98]',
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {isLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      {children}
    </button>
  )
})

Button.displayName = 'Button'

export { Button }

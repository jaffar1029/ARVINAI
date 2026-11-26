import clsx from 'clsx'

export function GlassCard({ 
  children, 
  className, 
  hoverEffect = false, 
  gradient = false,
  onClick 
}) {
  return (
    <div 
      onClick={onClick}
      className={clsx(
        'relative overflow-hidden rounded-2xl border border-border backdrop-blur-xl transition-all duration-300',
        'bg-surface/40 shadow-glass',
        hoverEffect && 'hover:bg-surface/60 hover:border-primary/30 hover:shadow-glass-hover hover:-translate-y-1 cursor-pointer',
        gradient && 'before:absolute before:inset-0 before:bg-gradient-to-br before:from-white/5 before:to-transparent before:pointer-events-none',
        className
      )}
    >
      {/* Noise texture overlay for authenticity */}
      <div className="absolute inset-0 opacity-[0.03] pointer-events-none bg-[url('https://grainy-gradients.vercel.app/noise.svg')] mix-blend-overlay"></div>
      
      {/* Content */}
      <div className="relative z-10 h-full">
        {children}
      </div>
    </div>
  )
}

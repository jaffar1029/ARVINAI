import { forwardRef } from 'react'
import { cn } from '../../lib/utils'

const Card = forwardRef(({ className, children, gradient = false, hover = false, ...props }, ref) => {
  return (
    <div
      ref={ref}
      className={cn(
        'bg-card text-card-foreground rounded-2xl border border-border shadow-sm p-6 transition-all duration-300',
        gradient && 'bg-gradient-to-br from-card to-primary/5',
        hover && 'hover:shadow-md hover:-translate-y-1 hover:border-primary/30 cursor-pointer',
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
})

Card.displayName = 'Card'

export { Card }

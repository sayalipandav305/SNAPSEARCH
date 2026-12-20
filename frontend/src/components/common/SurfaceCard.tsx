import type { HTMLAttributes, ReactNode } from 'react'

type SurfaceCardProps = HTMLAttributes<HTMLDivElement> & {
  children: ReactNode
}

export default function SurfaceCard({
  children,
  className = '',
  ...props
}: SurfaceCardProps) {
  return (
    <div
      className={`rounded-2xl border border-black/[0.08] bg-white p-5 ${className}`}
      {...props}
    >
      {children}
    </div>
  )
}

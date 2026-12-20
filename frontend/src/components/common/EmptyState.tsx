import type { ReactNode } from 'react'

type EmptyStateProps = {
  icon: ReactNode
  title: string
  description: string
  action?: ReactNode
}

export default function EmptyState({
  icon,
  title,
  description,
  action,
}: EmptyStateProps) {
  return (
    <div className="flex min-h-64 flex-col items-center justify-center rounded-2xl border border-dashed border-black/15 bg-white/60 px-6 py-12 text-center">
      <div className="mb-4 rounded-2xl bg-[#2F4BFF]/10 p-4 text-[#2F4BFF]">
        {icon}
      </div>
      <h3 className="text-lg font-bold text-[#16181D]">{title}</h3>
      <p className="mt-2 max-w-sm text-sm text-[#5B606B]">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  )
}

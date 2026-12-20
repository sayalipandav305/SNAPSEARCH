import type { ReactNode } from 'react'

type PageHeaderProps = {
  title: string
  description?: string
  action?: ReactNode
}

export default function PageHeader({
  title,
  description,
  action,
}: PageHeaderProps) {
  return (
    <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
      <div>
        <h1 className="ss-display text-3xl font-bold tracking-tight text-[#16181D]">
          {title}
        </h1>
        {description && (
          <p className="mt-2 text-sm text-[#5B606B]">{description}</p>
        )}
      </div>
      {action}
    </div>
  )
}

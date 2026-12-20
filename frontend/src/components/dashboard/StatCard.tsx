import type { ReactNode } from 'react'

type Props = {
  label: string
  value: string
  detail: string
  icon: ReactNode
}

export default function StatCard({ label, value, detail, icon }: Props) {
  return (
    <div className="rounded-2xl border border-black/[0.07] bg-white p-5">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-[#5B606B]">{label}</span>
        <span className="rounded-xl bg-[#2F4BFF]/10 p-2.5 text-[#2F4BFF]">{icon}</span>
      </div>
      <p className="ss-display mt-5 text-3xl font-bold text-[#16181D]">{value}</p>
      <p className="mt-1 text-xs text-[#8A8E98]">{detail}</p>
    </div>
  )
}

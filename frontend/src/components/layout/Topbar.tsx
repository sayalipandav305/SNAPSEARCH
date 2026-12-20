import { Menu, Search, Bell } from 'lucide-react'

type Props = { onMenuClick: () => void }

export default function Topbar({ onMenuClick }: Props) {
  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-black/[0.07] bg-[#ECEDEF]/90 px-5 backdrop-blur-md sm:px-8">
      <div className="flex items-center gap-3">
        <button onClick={onMenuClick} className="rounded-lg p-2 hover:bg-white lg:hidden" aria-label="Open menu"><Menu /></button>
        <div className="hidden items-center gap-2 rounded-xl border border-black/10 bg-white px-4 py-2.5 sm:flex">
          <Search size={17} className="text-gray-400" />
          <span className="text-sm text-gray-400">Search your workspace...</span>
          <kbd className="ml-8 rounded bg-gray-100 px-2 py-1 text-xs text-gray-500">⌘ K</kbd>
        </div>
        <span className="text-sm font-semibold sm:hidden">Workspace</span>
      </div>
      <button aria-label="Notifications" className="relative rounded-xl border border-black/10 bg-white p-3 text-gray-600 hover:text-[#2F4BFF]">
        <Bell size={18} />
        <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-[#2F4BFF]" />
      </button>
    </header>
  )
}

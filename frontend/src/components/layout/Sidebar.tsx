import {
  Camera, LayoutDashboard, FolderOpen, Images,
  ScanFace, Settings, LogOut, X, Sparkles
} from 'lucide-react'
import { NavLink } from 'react-router-dom'

type Props = {
  open: boolean
  onClose: () => void
  onLogout: () => void
}

const links = [
  { label: 'Overview', path: '/dashboard', icon: LayoutDashboard },
  { label: 'Albums', path: '/albums', icon: FolderOpen },
  { label: 'My Photos', path: '/my-photos', icon: Images },
  { label: 'Face Profile', path: '/face-profile', icon: ScanFace },
  { label: 'AI Matching', path: '/matching', icon: Sparkles },
  { label: 'Settings', path: '/settings', icon: Settings },
]

export default function Sidebar({ open, onClose, onLogout }: Props) {
  return (
    <>
      {open && <button aria-label="Close menu" onClick={onClose} className="fixed inset-0 z-40 bg-black/40 lg:hidden" />}
      <aside className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-black/10 bg-white p-5 transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="mb-12 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-[#2F4BFF] p-2 text-white"><Camera size={22} /></div>
            <span className="ss-display text-xl font-bold">SnapSearch</span>
          </div>
          <button onClick={onClose} className="lg:hidden" aria-label="Close sidebar"><X /></button>
        </div>
        <p className="mb-4 px-3 text-xs font-bold uppercase tracking-widest text-gray-400">Workspace</p>
        <nav className="flex-1 space-y-1">
          {links.map(({ label, path, icon: Icon }) => (
            <NavLink key={path} to={path} end={path === '/dashboard'} onClick={onClose}
              className={({ isActive }) => `flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-semibold transition ${isActive ? 'bg-[#2F4BFF]/10 text-[#2F4BFF]' : 'text-[#5B606B] hover:bg-gray-50'}`}>
              <Icon size={19} />{label}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-black/10 pt-4">
          <button onClick={onLogout} className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm font-semibold text-red-500 hover:bg-red-50">
            <LogOut size={19} />Sign out
          </button>
          <p className="mt-4 px-3 text-xs text-gray-400">SnapSearch AI · v2.0</p>
        </div>
      </aside>
    </>
  )
}

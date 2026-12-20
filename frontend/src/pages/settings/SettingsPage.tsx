import { useState } from 'react'
import { UserRound, Bell, Shield, LockKeyhole, Palette, Save, CheckCircle2 } from 'lucide-react'

const sections = [
  { id: 'profile', label: 'Profile', icon: UserRound },
  { id: 'notifications', label: 'Notifications', icon: Bell },
  { id: 'privacy', label: 'Privacy', icon: Shield },
  { id: 'security', label: 'Security', icon: LockKeyhole },
  { id: 'appearance', label: 'Appearance', icon: Palette },
]

export default function SettingsPage() {
  const [active, setActive] = useState('profile')
  const [displayName, setDisplayName] = useState('')
  const [email, setEmail] = useState('')
  const [saved, setSaved] = useState(false)
  const [notifications, setNotifications] = useState(true)
  const [emailUpdates, setEmailUpdates] = useState(false)

  function save() {
    setSaved(true)
    window.setTimeout(() => setSaved(false), 3000)
  }

  return (
    <div>
      <div className="mb-8">
        <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#2F4BFF]">Your preferences</p>
        <h1 className="ss-display text-3xl font-bold sm:text-4xl">Settings</h1>
        <p className="mt-2 text-sm text-[#5B606B]">Manage your account and application preferences.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[230px_1fr]">
        <nav className="flex gap-2 overflow-x-auto rounded-2xl border border-black/[0.07] bg-white p-3 lg:flex-col lg:overflow-visible lg:self-start">
          {sections.map(({ id, label, icon: Icon }) => (
            <button key={id} onClick={() => setActive(id)} className={`flex shrink-0 items-center gap-3 rounded-xl px-4 py-3 text-sm font-semibold transition ${active === id ? 'bg-[#2F4BFF]/10 text-[#2F4BFF]' : 'text-[#5B606B] hover:bg-gray-50'}`}>
              <Icon size={18} />{label}
            </button>
          ))}
        </nav>

        <section className="min-h-96 rounded-2xl border border-black/[0.07] bg-white p-6 sm:p-8">
          {active === 'profile' && (
            <>
              <h2 className="ss-display text-2xl font-bold">Profile information</h2>
              <p className="mt-1 text-sm text-[#5B606B]">Manage the information displayed on your account.</p>
              <div className="mt-7 max-w-xl space-y-5">
                <label className="block text-sm font-semibold">Display name
                  <input value={displayName} onChange={e => setDisplayName(e.target.value)} placeholder="Your name" className="mt-2 w-full rounded-xl border border-black/10 px-4 py-3 font-normal outline-none focus:border-[#2F4BFF]" />
                </label>
                <label className="block text-sm font-semibold">Email address
                  <input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="Your email" className="mt-2 w-full rounded-xl border border-black/10 px-4 py-3 font-normal outline-none focus:border-[#2F4BFF]" />
                </label>
                <p className="text-xs text-gray-400">These fields are local preview values and are not saved to your account yet.</p>
              </div>
            </>
          )}

          {active === 'notifications' && (
            <>
              <h2 className="ss-display text-2xl font-bold">Notifications</h2>
              <p className="mt-1 text-sm text-[#5B606B]">Choose which updates you want to receive.</p>
              <div className="mt-7 space-y-5">
                <label className="flex cursor-pointer items-center justify-between gap-4">
                  <div><p className="text-sm font-semibold">In-app notifications</p><p className="mt-1 text-xs text-[#5B606B]">Updates about your albums and photo matches.</p></div>
                  <input type="checkbox" checked={notifications} onChange={e => setNotifications(e.target.checked)} className="h-5 w-5 accent-[#2F4BFF]" />
                </label>
                <label className="flex cursor-pointer items-center justify-between gap-4">
                  <div><p className="text-sm font-semibold">Email updates</p><p className="mt-1 text-xs text-[#5B606B]">Receive relevant updates by email.</p></div>
                  <input type="checkbox" checked={emailUpdates} onChange={e => setEmailUpdates(e.target.checked)} className="h-5 w-5 accent-[#2F4BFF]" />
                </label>
              </div>
            </>
          )}

          {active === 'privacy' && (
            <>
              <h2 className="ss-display text-2xl font-bold">Privacy</h2>
              <p className="mt-1 text-sm text-[#5B606B]">Understand how your photos and face profile are used.</p>
              <div className="mt-7 space-y-4">
                <div className="rounded-xl bg-[#F7F8FA] p-5"><Shield className="mb-3 text-[#2F4BFF]" /><h3 className="font-semibold">Photo visibility</h3><p className="mt-2 text-sm text-[#5B606B]">Your matched-photo gallery is intended to show photos associated with your account.</p></div>
                <div className="rounded-xl bg-[#F7F8FA] p-5"><LockKeyhole className="mb-3 text-[#2F4BFF]" /><h3 className="font-semibold">Face profile data</h3><p className="mt-2 text-sm text-[#5B606B]">Face registration and matching access will follow the application's backend permissions.</p></div>
              </div>
            </>
          )}

          {active === 'security' && (
            <>
              <h2 className="ss-display text-2xl font-bold">Security</h2>
              <p className="mt-1 text-sm text-[#5B606B]">Account security information.</p>
              <div className="mt-7 rounded-xl bg-[#F7F8FA] p-5">
                <LockKeyhole className="mb-3 text-[#2F4BFF]" />
                <h3 className="font-semibold">Authentication</h3>
                <p className="mt-2 text-sm text-[#5B606B]">SnapSearch uses authenticated sessions for protected pages. Your existing login and token handling remain unchanged.</p>
              </div>
            </>
          )}

          {active === 'appearance' && (
            <>
              <h2 className="ss-display text-2xl font-bold">Appearance</h2>
              <p className="mt-1 text-sm text-[#5B606B]">Your workspace appearance.</p>
              <div className="mt-7 rounded-xl border-2 border-[#2F4BFF] bg-[#ECEDEF] p-5">
                <div className="mb-3 flex gap-2"><span className="h-5 w-5 rounded-full bg-[#2F4BFF]" /><span className="h-5 w-5 rounded-full bg-[#16181D]" /><span className="h-5 w-5 rounded-full bg-white" /></div>
                <p className="font-semibold">SnapSearch Light</p>
                <p className="mt-1 text-xs text-[#5B606B]">Current theme · Cool grey and cobalt blue.</p>
              </div>
            </>
          )}

          <div className="mt-8 flex flex-wrap items-center gap-4 border-t border-black/[0.07] pt-6">
            <button onClick={save} className="inline-flex items-center gap-2 rounded-xl bg-[#2F4BFF] px-5 py-3 text-sm font-semibold text-white hover:bg-[#2339D6]"><Save size={16} /> Save preferences</button>
            {saved && <span className="flex items-center gap-2 text-sm text-[#2F4BFF]"><CheckCircle2 size={17} /> Preview state saved</span>}
          </div>
          <p className="mt-4 text-xs text-gray-400">Settings are currently local preview state. Account persistence will be connected later.</p>
        </section>
      </div>
    </div>
  )
}

import { Link } from 'react-router-dom'
import { FolderOpen, Images, ScanFace, ArrowUpRight, Plus, Camera } from 'lucide-react'
import StatCard from '../../components/dashboard/StatCard'

const quickActions = [
  { title: 'Create an album', description: 'Start a new event collection.', path: '/albums', icon: FolderOpen },
  { title: 'Find my photos', description: 'See photos matched to your face.', path: '/my-photos', icon: Images },
  { title: 'Set up face profile', description: 'Register your face for matching.', path: '/face-profile', icon: ScanFace },
]

export default function DashboardPage() {
  return (
    <div className="space-y-9">
      <section className="relative overflow-hidden rounded-[28px] bg-[#16181D] px-7 py-10 text-white sm:px-10 sm:py-12">
        <div className="relative z-10 max-w-2xl">
          <span className="mb-4 inline-flex rounded-full border border-white/20 px-3 py-1.5 text-xs font-semibold text-white/70">YOUR PERSONAL PHOTO SPACE</span>
          <h1 className="ss-display text-4xl font-bold leading-tight sm:text-5xl">Every moment.<br />Find your frame.</h1>
          <p className="mt-4 max-w-lg text-sm leading-6 text-white/65">Discover your photos from shared event albums with AI-powered face matching.</p>
          <Link to="/albums" className="mt-7 inline-flex items-center gap-2 rounded-xl bg-[#2F4BFF] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#2339D6]">
            <Plus size={17} /> Explore albums
          </Link>
        </div>
        <div className="pointer-events-none absolute -right-10 -top-24 h-80 w-80 rounded-full border-[45px] border-white/[0.04]" />
        <div className="pointer-events-none absolute -bottom-32 right-24 h-72 w-72 rounded-full bg-[#2F4BFF]/20 blur-3xl" />
        <Camera className="absolute bottom-8 right-8 hidden text-white/10 sm:block" size={150} strokeWidth={1} />
      </section>

      <section>
        <div className="mb-5 flex items-end justify-between">
          <div>
            <h2 className="ss-display text-2xl font-bold">Your workspace</h2>
            <p className="mt-1 text-sm text-[#5B606B]">Your photo activity at a glance.</p>
          </div>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          <StatCard label="Joined albums" value="—" detail="Album activity will appear here" icon={<FolderOpen size={19} />} />
          <StatCard label="Matched photos" value="—" detail="Your discovered photos" icon={<Images size={19} />} />
          <StatCard label="Face profile" value="Not set up" detail="Complete your face registration" icon={<ScanFace size={19} />} />
        </div>
      </section>

      <section>
        <div className="mb-5">
          <h2 className="ss-display text-2xl font-bold">Get started</h2>
          <p className="mt-1 text-sm text-[#5B606B]">A few things you can do with SnapSearch.</p>
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {quickActions.map(({ title, description, path, icon: Icon }) => (
            <Link key={path} to={path} className="group rounded-2xl border border-black/[0.07] bg-white p-6 transition hover:-translate-y-1 hover:shadow-lg hover:shadow-black/5">
              <div className="mb-5 flex items-center justify-between">
                <div className="rounded-xl bg-[#2F4BFF]/10 p-3 text-[#2F4BFF]"><Icon size={21} /></div>
                <ArrowUpRight size={19} className="text-gray-400 transition group-hover:-translate-y-1 group-hover:translate-x-1 group-hover:text-[#2F4BFF]" />
              </div>
              <h3 className="font-bold">{title}</h3>
              <p className="mt-2 text-sm text-[#5B606B]">{description}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="rounded-2xl border border-dashed border-black/15 bg-white/60 p-8 text-center">
        <Images className="mx-auto mb-3 text-gray-400" size={28} />
        <h3 className="font-bold">Your recent albums will show up here</h3>
        <p className="mt-2 text-sm text-[#5B606B]">Create or join an event album to get started.</p>
      </section>
    </div>
  )
}

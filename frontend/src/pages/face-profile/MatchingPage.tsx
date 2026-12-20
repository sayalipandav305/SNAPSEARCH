import { Link } from 'react-router-dom'
import { Sparkles, ScanFace, Images, ArrowRight, Clock3, ShieldCheck } from 'lucide-react'

export default function MatchingPage() {
  return (
    <div>
      <div className="mb-8">
        <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#2F4BFF]">AI-powered discovery</p>
        <h1 className="ss-display text-3xl font-bold sm:text-4xl">Face Matching</h1>
        <p className="mt-2 text-sm text-[#5B606B]">Discover your moments across shared event albums.</p>
      </div>

      <section className="relative overflow-hidden rounded-3xl bg-[#16181D] p-8 text-white sm:p-10">
        <div className="relative z-10 max-w-xl">
          <div className="mb-5 inline-flex rounded-full bg-white/10 p-3 text-[#AAB7FF]"><Sparkles size={24} /></div>
          <h2 className="ss-display text-3xl font-bold">Your moments,<br />automatically discovered.</h2>
          <p className="mt-4 text-sm leading-6 text-white/60">Once your face profile is registered and event photos are processed, matching photos will appear in your personal gallery.</p>
          <Link to="/face-profile" className="mt-7 inline-flex items-center gap-2 rounded-xl bg-[#2F4BFF] px-5 py-3 text-sm font-semibold hover:bg-[#2339D6]">
            Set up face profile <ArrowRight size={17} />
          </Link>
        </div>
        <ScanFace className="absolute -bottom-8 -right-8 text-white/[0.06]" size={220} strokeWidth={1} />
      </section>

      <div className="my-7 grid gap-4 sm:grid-cols-3">
        {[
          { title: 'Face profile', value: 'Not verified', icon: ScanFace },
          { title: 'Albums processed', value: '—', icon: Images },
          { title: 'Matching status', value: 'Not started', icon: Clock3 },
        ].map(item => (
          <div key={item.title} className="rounded-2xl border border-black/[0.07] bg-white p-5">
            <div className="flex items-center justify-between text-sm text-[#5B606B]">{item.title}<item.icon size={19} /></div>
            <p className="ss-display mt-4 text-xl font-bold">{item.value}</p>
          </div>
        ))}
      </div>

      <section className="rounded-2xl border border-dashed border-black/15 bg-white/60 p-12 text-center">
        <Images size={34} className="mx-auto mb-4 text-gray-400" />
        <h3 className="font-bold">No matching results yet</h3>
        <p className="mx-auto mt-2 max-w-md text-sm text-[#5B606B]">Register your face profile and join an album to start discovering your photos.</p>
        <div className="mt-5 flex flex-wrap justify-center gap-3">
          <Link to="/face-profile" className="rounded-xl bg-[#2F4BFF] px-5 py-3 text-sm font-semibold text-white">Register face</Link>
          <Link to="/albums" className="rounded-xl border border-black/10 bg-white px-5 py-3 text-sm font-semibold">Explore albums</Link>
        </div>
      </section>

      <div className="mt-5 flex items-start gap-3 rounded-xl border border-[#2F4BFF]/15 bg-[#2F4BFF]/5 p-4 text-sm text-[#5B606B]">
        <ShieldCheck size={19} className="shrink-0 text-[#2F4BFF]" />
        Matching status and results shown here will be populated from the existing face-processing services during backend integration.
      </div>
    </div>
  )
}

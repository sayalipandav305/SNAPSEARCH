import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, FolderOpen, Image, Users, Upload, MoreHorizontal } from 'lucide-react'

export default function AlbumDetailPage() {
  const { albumId } = useParams()

  return (
    <div>
      <Link to="/albums" className="mb-7 inline-flex items-center gap-2 text-sm font-semibold text-[#5B606B] hover:text-[#2F4BFF]">
        <ArrowLeft size={17} /> Back to albums
      </Link>

      <div className="overflow-hidden rounded-3xl bg-[#16181D] p-8 text-white sm:p-10">
        <div className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
          <div>
            <span className="text-xs font-bold uppercase tracking-widest text-white/50">EVENT ALBUM</span>
            <h1 className="ss-display mt-3 text-4xl font-bold">Album details</h1>
            <p className="mt-2 text-sm text-white/60">Album reference: {albumId}</p>
          </div>
          <Link to={`/albums/${albumId}/upload`} className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#2F4BFF] px-5 py-3 text-sm font-semibold hover:bg-[#2339D6]">
            <Upload size={17} /> Upload photos
          </Link>
        </div>
      </div>

      <div className="my-7 grid gap-4 sm:grid-cols-3">
        {[
          { label: 'Photos', value: '—', icon: Image },
          { label: 'Members', value: '—', icon: Users },
          { label: 'Album status', value: 'Preview', icon: FolderOpen },
        ].map(item => (
          <div key={item.label} className="rounded-2xl border border-black/[0.07] bg-white p-5">
            <div className="flex items-center justify-between text-sm text-[#5B606B]">
              {item.label}<item.icon size={18} />
            </div>
            <p className="ss-display mt-3 text-2xl font-bold">{item.value}</p>
          </div>
        ))}
      </div>

      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="ss-display text-2xl font-bold">Album photos</h2>
          <p className="mt-1 text-sm text-[#5B606B]">Photos uploaded to this event.</p>
        </div>
        <button aria-label="More album actions" className="rounded-xl border border-black/10 bg-white p-3 text-gray-500"><MoreHorizontal size={19} /></button>
      </div>

      <div className="rounded-2xl border border-dashed border-black/15 bg-white/60 px-6 py-16 text-center">
        <Image size={36} className="mx-auto mb-4 text-gray-400" />
        <h3 className="font-bold">No photos to display yet</h3>
        <p className="mt-2 text-sm text-[#5B606B]">Your album gallery will appear here after photos are uploaded.</p>
      </div>
      <p className="mt-4 text-center text-xs text-gray-400">Album detail preview · API integration pending</p>
    </div>
  )
}

import { useMemo, useState } from 'react'
import { Search, Images, SlidersHorizontal } from 'lucide-react'
import PhotoGrid, { type Photo } from '../../components/photos/PhotoGrid'

const demoPhotos: Photo[] = [
  { id: '1', name: 'Event moment 01', album: 'College Fest', date: '2026', url: 'https://images.unsplash.com/photo-1523580494863-6f3031224c94?w=700' },
  { id: '2', name: 'Event moment 02', album: 'College Fest', date: '2026', url: 'https://images.unsplash.com/photo-1511578314322-379afb476865?w=700' },
  { id: '3', name: 'Event moment 03', album: 'Tech Symposium', date: '2026', url: 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=700' },
  { id: '4', name: 'Event moment 04', album: 'College Fest', date: '2026', url: 'https://images.unsplash.com/photo-1501386761578-eac5c94b800a?w=700' },
  { id: '5', name: 'Event moment 05', album: 'Tech Symposium', date: '2026', url: 'https://images.unsplash.com/photo-1517486808906-6ca8b3f04846?w=700' },
  { id: '6', name: 'Event moment 06', album: 'College Fest', date: '2026', url: 'https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=700' },
  { id: '7', name: 'Event moment 07', album: 'Tech Symposium', date: '2026', url: 'https://images.unsplash.com/photo-1511632765486-a01980e01a18?w=700' },
  { id: '8', name: 'Event moment 08', album: 'College Fest', date: '2026', url: 'https://images.unsplash.com/photo-1517457373958-b7bdd4587205?w=700' },
]

export default function MyPhotosPage() {
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState('All')

  const filtered = useMemo(() => demoPhotos.filter(photo =>
    (filter === 'All' || photo.album === filter) &&
    `${photo.name} ${photo.album}`.toLowerCase().includes(query.toLowerCase())
  ), [query, filter])

  return (
    <div>
      <div className="mb-8">
        <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#2F4BFF]">Your personal collection</p>
        <h1 className="ss-display text-3xl font-bold sm:text-4xl">My Photos</h1>
        <p className="mt-2 text-sm text-[#5B606B]">All the moments where you've been found.</p>
      </div>

      <div className="mb-7 flex flex-col gap-3 sm:flex-row">
        <div className="flex flex-1 items-center gap-3 rounded-xl border border-black/10 bg-white px-4 py-3">
          <Search size={18} className="text-gray-400" />
          <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search your photos..." className="w-full bg-transparent text-sm outline-none" />
        </div>
        <div className="flex items-center gap-2 rounded-xl border border-black/10 bg-white px-4 py-3">
          <SlidersHorizontal size={17} className="text-gray-400" />
          <select value={filter} onChange={e => setFilter(e.target.value)} className="bg-transparent text-sm font-semibold outline-none">
            <option>All</option>
            <option>College Fest</option>
            <option>Tech Symposium</option>
          </select>
        </div>
      </div>

      <div className="mb-5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Images size={19} className="text-[#2F4BFF]" />
          <h2 className="font-bold">Matched photos</h2>
        </div>
        <span className="text-sm text-[#5B606B]">{filtered.length} photos</span>
      </div>

      <PhotoGrid photos={filtered} />
      <p className="mt-5 text-center text-xs text-gray-400">Demonstration gallery · Sample images only · Real face-matched photos will load after API integration.</p>
    </div>
  )
}

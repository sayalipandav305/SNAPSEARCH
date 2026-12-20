import { useState } from 'react'
import { Check } from 'lucide-react'

export type Photo = {
  id: string
  url: string
  name: string
  album: string
  date: string
}

type Props = {
  photos: Photo[]
  selectable?: boolean
}

export default function PhotoGrid({ photos, selectable = true }: Props) {
  const [selected, setSelected] = useState<string[]>([])

  function toggle(id: string) {
    setSelected(current =>
      current.includes(id)
        ? current.filter(item => item !== id)
        : [...current, id]
    )
  }

  if (!photos.length) {
    return (
      <div className="rounded-2xl border border-dashed border-black/15 bg-white/60 p-16 text-center">
        <p className="font-semibold">No photos found</p>
        <p className="mt-2 text-sm text-[#5B606B]">Your photos will appear here.</p>
      </div>
    )
  }

  return (
    <>
      {selected.length > 0 && (
        <div className="mb-4 flex items-center justify-between rounded-xl bg-[#2F4BFF]/10 px-4 py-3 text-sm text-[#2F4BFF]">
          <span className="font-semibold">{selected.length} photos selected</span>
          <button onClick={() => setSelected([])} className="font-semibold">Clear selection</button>
        </div>
      )}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
        {photos.map(photo => {
          const active = selected.includes(photo.id)
          return (
            <button
              key={photo.id}
              type="button"
              onClick={() => selectable && toggle(photo.id)}
              className={`group relative aspect-square overflow-hidden rounded-2xl bg-gray-200 text-left ${active ? 'ring-4 ring-[#2F4BFF]' : ''}`}
            >
              <img src={photo.url} alt={photo.name} loading="lazy" className="h-full w-full object-cover transition duration-500 group-hover:scale-105" />
              <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 transition group-hover:opacity-100" />
              <div className="absolute bottom-0 left-0 right-0 p-3 text-white opacity-0 transition group-hover:opacity-100">
                <p className="truncate text-xs font-semibold">{photo.name}</p>
                <p className="mt-1 text-[10px] text-white/70">{photo.album}</p>
              </div>
              {selectable && (
                <span className={`absolute right-3 top-3 flex h-7 w-7 items-center justify-center rounded-full border ${active ? 'border-[#2F4BFF] bg-[#2F4BFF] text-white' : 'border-white/80 bg-black/20 text-transparent group-hover:text-white'}`}>
                  <Check size={15} />
                </span>
              )}
            </button>
          )
        })}
      </div>
    </>
  )
}

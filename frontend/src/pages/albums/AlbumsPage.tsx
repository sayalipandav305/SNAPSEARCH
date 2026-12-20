import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Plus, Search, FolderOpen, Image, Users, X,
  ArrowUpRight, KeyRound
} from 'lucide-react'

type Album = {
  id: string
  name: string
  description: string
  code: string
  images: number
  members: number
  role: string
}

const initialAlbums: Album[] = [
  {
    id: 'demo-1',
    name: 'College Fest 2026',
    description: 'Memories from our annual college celebration.',
    code: 'FEST26',
    images: 128,
    members: 34,
    role: 'Member',
  },
  {
    id: 'demo-2',
    name: 'Tech Symposium',
    description: 'A collection of technical events and moments.',
    code: 'TECH26',
    images: 86,
    members: 21,
    role: 'Member',
  },
]

type Modal = 'create' | 'join' | null

export default function AlbumsPage() {
  const [albums, setAlbums] = useState(initialAlbums)
  const [modal, setModal] = useState<Modal>(null)
  const [search, setSearch] = useState('')
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [code, setCode] = useState('')
  const [message, setMessage] = useState('')

  const filteredAlbums = useMemo(
    () => albums.filter(album =>
      `${album.name} ${album.description}`.toLowerCase().includes(search.toLowerCase())
    ),
    [albums, search]
  )

  function createAlbum(e: React.FormEvent) {
    e.preventDefault()
    if (!name.trim()) return

    const newAlbum: Album = {
      id: crypto.randomUUID(),
      name: name.trim(),
      description: description.trim() || 'Your new event album.',
      code: Math.random().toString(36).slice(2, 8).toUpperCase(),
      images: 0,
      members: 1,
      role: 'Owner',
    }

    setAlbums(current => [newAlbum, ...current])
    setName('')
    setDescription('')
    setModal(null)
    setMessage('Album created in this preview.')
  }

  function joinAlbum(e: React.FormEvent) {
    e.preventDefault()
    const normalized = code.trim().toUpperCase()
    const existing = albums.find(album => album.code === normalized)

    if (existing) {
      setMessage(`You already have ${existing.name} in this preview.`)
    } else {
      setMessage('Album joining will be connected to the backend in the integration phase.')
    }
    setCode('')
    setModal(null)
  }

  return (
    <div>
      <div className="mb-8 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
        <div>
          <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#2F4BFF]">Your collections</p>
          <h1 className="ss-display text-3xl font-bold sm:text-4xl">Albums</h1>
          <p className="mt-2 text-sm text-[#5B606B]">All your event memories, organised in one place.</p>
        </div>
        <div className="flex flex-wrap gap-3">
          <button onClick={() => { setModal('join'); setMessage('') }} className="inline-flex items-center gap-2 rounded-xl border border-black/10 bg-white px-4 py-3 text-sm font-semibold hover:bg-gray-50">
            <KeyRound size={17} /> Join album
          </button>
          <button onClick={() => { setModal('create'); setMessage('') }} className="inline-flex items-center gap-2 rounded-xl bg-[#2F4BFF] px-4 py-3 text-sm font-semibold text-white hover:bg-[#2339D6]">
            <Plus size={17} /> Create album
          </button>
        </div>
      </div>

      {message && (
        <div className="mb-5 flex items-center justify-between rounded-xl border border-[#2F4BFF]/20 bg-[#2F4BFF]/5 px-4 py-3 text-sm text-[#2F4BFF]">
          {message}
          <button onClick={() => setMessage('')} aria-label="Dismiss"><X size={17} /></button>
        </div>
      )}

      <div className="mb-6 flex items-center gap-3 rounded-xl border border-black/10 bg-white px-4 py-3">
        <Search size={18} className="text-gray-400" />
        <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search albums..." className="w-full bg-transparent text-sm outline-none" />
      </div>

      <div className="mb-5 flex items-center justify-between">
        <h2 className="font-bold">All albums</h2>
        <span className="text-sm text-[#5B606B]">{filteredAlbums.length} collections</span>
      </div>

      {filteredAlbums.length ? (
        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {filteredAlbums.map(album => (
            <article key={album.id} className="group overflow-hidden rounded-2xl border border-black/[0.07] bg-white transition hover:-translate-y-1 hover:shadow-lg hover:shadow-black/5">
              <div className="relative flex h-40 items-center justify-center overflow-hidden bg-gradient-to-br from-[#DCE2FF] via-[#EEF0FF] to-[#C8D2FF]">
                <div className="absolute -right-8 -top-16 h-48 w-48 rounded-full border-[25px] border-white/30" />
                <div className="absolute -bottom-20 -left-5 h-48 w-48 rounded-full border-[25px] border-white/30" />
                <FolderOpen size={48} strokeWidth={1.2} className="relative text-[#2F4BFF]/50" />
                <span className="absolute left-4 top-4 rounded-full bg-white/80 px-3 py-1 text-xs font-semibold text-[#2F4BFF]">{album.role}</span>
              </div>
              <div className="p-5">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h3 className="font-bold">{album.name}</h3>
                    <p className="mt-1 line-clamp-2 text-sm text-[#5B606B]">{album.description}</p>
                  </div>
                  <Link to={`/albums/${album.id}`} aria-label={`Open ${album.name}`} className="rounded-lg p-2 text-gray-400 hover:bg-[#2F4BFF]/10 hover:text-[#2F4BFF]">
                    <ArrowUpRight size={19} />
                  </Link>
                </div>
                <div className="mt-5 flex items-center gap-5 border-t border-black/[0.07] pt-4 text-xs text-[#5B606B]">
                  <span className="flex items-center gap-1.5"><Image size={15} />{album.images} photos</span>
                  <span className="flex items-center gap-1.5"><Users size={15} />{album.members} members</span>
                </div>
                <p className="mt-3 text-xs text-gray-400">Invite code: <span className="font-semibold tracking-wider text-[#16181D]">{album.code}</span></p>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <div className="rounded-2xl border border-dashed border-black/15 bg-white/60 px-6 py-16 text-center">
          <FolderOpen className="mx-auto mb-4 text-gray-400" size={34} />
          <h3 className="font-bold">No albums found</h3>
          <p className="mt-2 text-sm text-[#5B606B]">Try another search or create a new album.</p>
        </div>
      )}

      {modal && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/50 p-4" onMouseDown={e => { if (e.target === e.currentTarget) setModal(null) }}>
          <div className="w-full max-w-md rounded-3xl bg-white p-6 shadow-2xl">
            <div className="mb-6 flex items-center justify-between">
              <div>
                <h2 className="ss-display text-2xl font-bold">{modal === 'create' ? 'Create an album' : 'Join an album'}</h2>
                <p className="mt-1 text-sm text-[#5B606B]">{modal === 'create' ? 'Start collecting event memories.' : 'Enter the invite code shared with you.'}</p>
              </div>
              <button onClick={() => setModal(null)} className="rounded-lg p-2 hover:bg-gray-100" aria-label="Close"><X /></button>
            </div>

            {modal === 'create' ? (
              <form onSubmit={createAlbum} className="space-y-4">
                <label className="block text-sm font-semibold">Album name
                  <input required maxLength={80} value={name} onChange={e => setName(e.target.value)} placeholder="e.g. College Fest 2026" className="mt-2 w-full rounded-xl border border-black/10 px-4 py-3 font-normal outline-none focus:border-[#2F4BFF]" />
                </label>
                <label className="block text-sm font-semibold">Description
                  <textarea maxLength={250} value={description} onChange={e => setDescription(e.target.value)} placeholder="Tell everyone what this album is about..." rows={3} className="mt-2 w-full resize-none rounded-xl border border-black/10 px-4 py-3 font-normal outline-none focus:border-[#2F4BFF]" />
                </label>
                <button className="w-full rounded-xl bg-[#2F4BFF] py-3 font-semibold text-white hover:bg-[#2339D6]">Create album</button>
              </form>
            ) : (
              <form onSubmit={joinAlbum} className="space-y-4">
                <label className="block text-sm font-semibold">Album invite code
                  <input required maxLength={20} value={code} onChange={e => setCode(e.target.value.toUpperCase())} placeholder="Enter code" className="mt-2 w-full rounded-xl border border-black/10 px-4 py-3 font-semibold uppercase tracking-widest outline-none focus:border-[#2F4BFF]" />
                </label>
                <button className="w-full rounded-xl bg-[#2F4BFF] py-3 font-semibold text-white hover:bg-[#2339D6]">Continue</button>
              </form>
            )}
            <p className="mt-4 text-center text-xs text-gray-400">Preview mode · Backend integration comes later</p>
          </div>
        </div>
      )}
    </div>
  )
}

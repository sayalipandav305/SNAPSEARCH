import { useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, UploadCloud, ImagePlus, X, CheckCircle2 } from 'lucide-react'

type Preview = {
  id: string
  file: File
  url: string
}

export default function UploadPhotosPage() {
  const inputRef = useRef<HTMLInputElement>(null)
  const previewsRef = useRef<Preview[]>([])
  const { albumId } = useParams()
  const [previews, setPreviews] = useState<Preview[]>([])
  const [dragging, setDragging] = useState(false)

  useEffect(() => {
    return () => {
      previewsRef.current.forEach(preview => {
        URL.revokeObjectURL(preview.url)
      })
      previewsRef.current = []
    }
  }, [])

  function addFiles(incoming: FileList | null) {
    if (!incoming) return

    const images = Array.from(incoming).filter(file =>
      file.type.startsWith('image/')
    )

    const added = images.map(file => ({
      id: crypto.randomUUID(),
      file,
      url: URL.createObjectURL(file),
    }))

    previewsRef.current = [...previewsRef.current, ...added]
    setPreviews(current => [...current, ...added])

    if (inputRef.current) {
      inputRef.current.value = ''
    }
  }

  function removeFile(id: string) {
    const preview = previewsRef.current.find(item => item.id === id)

    if (preview) {
      URL.revokeObjectURL(preview.url)
    }

    previewsRef.current = previewsRef.current.filter(item => item.id !== id)
    setPreviews(current => current.filter(item => item.id !== id))
  }

  function clearFiles() {
    previewsRef.current.forEach(preview => {
      URL.revokeObjectURL(preview.url)
    })

    previewsRef.current = []
    setPreviews([])
  }

  return (
    <div>
      <Link
        to={albumId ? `/albums/${albumId}` : '/albums'}
        className="mb-7 inline-flex items-center gap-2 text-sm font-semibold text-[#5B606B] hover:text-[#2F4BFF]"
      >
        <ArrowLeft size={17} /> Back to album
      </Link>

      <div className="mb-8">
        <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#2F4BFF]">
          Album management
        </p>
        <h1 className="ss-display text-3xl font-bold sm:text-4xl">
          Upload photos
        </h1>
        <p className="mt-2 text-sm text-[#5B606B]">
          Add event photos for AI-powered face matching.
        </p>
        {albumId && (
          <p className="mt-2 text-xs text-gray-400">
            Album reference: {albumId}
          </p>
        )}
      </div>

      <div
        onDragOver={e => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={e => {
          e.preventDefault()
          setDragging(false)
          addFiles(e.dataTransfer.files)
        }}
        className={`rounded-3xl border-2 border-dashed p-10 text-center transition sm:p-16 ${
          dragging
            ? 'border-[#2F4BFF] bg-[#2F4BFF]/5'
            : 'border-black/15 bg-white/60'
        }`}
      >
        <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-[#2F4BFF]/10 text-[#2F4BFF]">
          <UploadCloud size={30} />
        </div>
        <h2 className="ss-display text-2xl font-bold">
          Drop your photos here
        </h2>
        <p className="mt-2 text-sm text-[#5B606B]">
          Or browse images from your device.
        </p>
        <button
          onClick={() => inputRef.current?.click()}
          className="mt-6 rounded-xl bg-[#2F4BFF] px-6 py-3 text-sm font-semibold text-white hover:bg-[#2339D6]"
        >
          Choose photos
        </button>
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          multiple
          className="hidden"
          onChange={e => addFiles(e.target.files)}
        />
        <p className="mt-4 text-xs text-gray-400">
          Image files only · Upload is currently a local preview.
        </p>
      </div>

      {previews.length > 0 && (
        <div className="mt-8">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-bold">
              Selected photos ({previews.length})
            </h2>
            <button
              onClick={clearFiles}
              className="text-sm font-semibold text-red-500"
            >
              Clear all
            </button>
          </div>

          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
            {previews.map(preview => (
              <div
                key={preview.id}
                className="relative overflow-hidden rounded-xl border border-black/10 bg-white"
              >
                <img
                  src={preview.url}
                  alt={preview.file.name}
                  className="aspect-square w-full object-cover"
                />
                <div className="flex items-center justify-between gap-2 p-3">
                  <span className="truncate text-xs font-medium">
                    {preview.file.name}
                  </span>
                  <button
                    onClick={() => removeFile(preview.id)}
                    aria-label={`Remove ${preview.file.name}`}
                    className="shrink-0 text-red-500"
                  >
                    <X size={16} />
                  </button>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-6 flex items-start gap-3 rounded-xl border border-[#2F4BFF]/15 bg-[#2F4BFF]/5 p-4 text-sm text-[#2F4BFF]">
            <CheckCircle2 size={19} className="mt-0.5 shrink-0" />
            <p>
              {previews.length} image(s) selected. Actual server upload and
              face processing will be connected during backend integration.
            </p>
          </div>
        </div>
      )}

      {previews.length === 0 && (
        <div className="mt-8 flex items-center gap-3 rounded-xl border border-black/[0.07] bg-white p-5 text-sm text-[#5B606B]">
          <ImagePlus size={21} className="text-[#2F4BFF]" />
          Selected images will appear here before upload.
        </div>
      )}
    </div>
  )
}

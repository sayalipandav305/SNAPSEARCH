import { useEffect, useRef, useState } from 'react'
import { ScanFace, UploadCloud, ShieldCheck, Sparkles, CheckCircle2, RefreshCw } from 'lucide-react'

export default function FaceProfilePage() {
  const inputRef = useRef<HTMLInputElement>(null)
  const [photo, setPhoto] = useState<string | null>(null)
  const [fileName, setFileName] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    return () => {
      }
  }, [photo])

  function handleFile(file?: File) {
    if (!file || !file.type.startsWith('image/')) return
    setPhoto(URL.createObjectURL(file))
    setFileName(file.name)
    setMessage('')
  }

  return (
    <div className="mx-auto max-w-5xl">
      <div className="mb-8">
        <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#2F4BFF]">AI identity setup</p>
        <h1 className="ss-display text-3xl font-bold sm:text-4xl">Your Face Profile</h1>
        <p className="mt-2 text-sm text-[#5B606B]">Register a clear photo so SnapSearch can help find you in event albums.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <section className="rounded-3xl border border-black/[0.07] bg-white p-6 sm:p-8">
          <div className="mb-6 flex items-center gap-3">
            <div className="rounded-xl bg-[#2F4BFF]/10 p-3 text-[#2F4BFF]"><ScanFace size={23} /></div>
            <div>
              <h2 className="font-bold">Face registration</h2>
              <p className="text-xs text-[#5B606B]">Profile photo selection</p>
            </div>
          </div>

          <div className="flex min-h-72 flex-col items-center justify-center rounded-2xl border-2 border-dashed border-black/15 bg-[#F7F8FA] p-6 text-center">
            {photo ? (
              <>
                <img src={photo} alt="Selected face profile" className="mb-4 h-44 w-44 rounded-2xl object-cover" />
                <p className="max-w-full truncate text-sm font-semibold">{fileName}</p>
                <button onClick={() => inputRef.current?.click()} className="mt-3 inline-flex items-center gap-2 text-sm font-semibold text-[#2F4BFF]"><RefreshCw size={15} /> Change photo</button>
              </>
            ) : (
              <>
                <div className="mb-4 rounded-2xl bg-[#2F4BFF]/10 p-5 text-[#2F4BFF]"><UploadCloud size={30} /></div>
                <h3 className="font-bold">Upload a clear face photo</h3>
                <p className="mt-2 max-w-xs text-sm text-[#5B606B]">Choose a well-lit, front-facing photo with your face clearly visible.</p>
                <button onClick={() => inputRef.current?.click()} className="mt-5 rounded-xl bg-[#2F4BFF] px-5 py-3 text-sm font-semibold text-white hover:bg-[#2339D6]">Choose image</button>
              </>
            )}
            <input ref={inputRef} type="file" accept="image/*" className="hidden" onChange={e => handleFile(e.target.files?.[0])} />
          </div>

          {photo && (
            <button onClick={() => setMessage('Photo selected in preview mode. Face registration will be connected to the existing API in the integration phase.')} className="mt-5 w-full rounded-xl bg-[#2F4BFF] py-3.5 text-sm font-semibold text-white hover:bg-[#2339D6]">
              Register face profile
            </button>
          )}

          {message && <p className="mt-4 rounded-xl bg-[#2F4BFF]/5 p-3 text-sm text-[#2F4BFF]">{message}</p>}
          <p className="mt-4 text-center text-xs text-gray-400">Preview only · No face data is uploaded or stored yet.</p>
        </section>

        <div className="space-y-5">
          <section className="rounded-3xl border border-black/[0.07] bg-white p-6">
            <h2 className="font-bold">Photo guidelines</h2>
            <div className="mt-5 space-y-4">
              {[
                'Face the camera directly.',
                'Use good, even lighting.',
                'Avoid sunglasses or face coverings.',
                'Use a photo with only you in it.',
                'Avoid blurry or heavily edited images.',
              ].map(item => (
                <div key={item} className="flex items-start gap-3 text-sm text-[#5B606B]">
                  <CheckCircle2 size={17} className="mt-0.5 shrink-0 text-[#2F4BFF]" />{item}
                </div>
              ))}
            </div>
          </section>

          <section className="rounded-3xl bg-[#16181D] p-6 text-white">
            <div className="mb-4 flex items-center gap-2"><Sparkles size={19} className="text-[#8EA0FF]" /><span className="font-bold">How matching works</span></div>
            <p className="text-sm leading-6 text-white/65">SnapSearch uses AI-powered face recognition to compare your registered face with faces detected in event album photos.</p>
            <div className="mt-5 flex items-center gap-2 text-xs text-white/50"><ShieldCheck size={16} /> Privacy-conscious access controls</div>
          </section>
        </div>
      </div>
    </div>
  )
}

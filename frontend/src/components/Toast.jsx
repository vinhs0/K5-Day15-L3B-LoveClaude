import { useEffect } from 'react'

export default function Toast({ toast, onDone }) {
  useEffect(() => {
    if (!toast) return
    const t = setTimeout(onDone, toast.action ? 5000 : 2600)
    return () => clearTimeout(t)
  }, [toast, onDone])

  if (!toast) return null
  return (
    <div className="no-print pointer-events-none fixed inset-x-0 bottom-24 z-30 flex justify-center px-6">
      <div role="status" className="anim-fade-up pointer-events-auto flex items-center gap-4 rounded-ctl bg-ink px-4 py-2.5 text-label text-paper shadow-lg">
        <span>{toast.message}</span>
        {toast.action && (
          <button
            type="button"
            className="font-semibold underline underline-offset-4 hover:no-underline"
            onClick={() => {
              toast.action.run()
              onDone()
            }}
          >
            {toast.action.label}
          </button>
        )}
      </div>
    </div>
  )
}

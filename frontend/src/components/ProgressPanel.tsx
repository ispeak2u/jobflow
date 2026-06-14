import { useRef, useState } from 'react'
import { BASE } from '../api/client'

interface BoardProgress {
  board: string
  status: 'running' | 'done' | 'error' | 'cached'
  count: number
  error?: string
}

interface Props {
  onComplete: () => void
  onPartialUpdate?: () => void
}

const STATUS_ICON: Record<string, string> = {
  running: '⏳',
  done: '✅',
  error: '⚠️',
  cached: '💾',
}

export default function ProgressPanel({ onComplete, onPartialUpdate }: Props) {
  const [running, setRunning] = useState(false)
  const [boards, setBoards] = useState<BoardProgress[]>([])
  const sourceRef = useRef<EventSource | null>(null)

  const stop = () => {
    if (sourceRef.current) {
      sourceRef.current.close()
      sourceRef.current = null
    }
    setRunning(false)
  }

  const start = (forceRefresh: boolean) => {
    setRunning(true)
    setBoards([])

    const url = `${BASE}/search/run${forceRefresh ? '?force_refresh=true' : ''}`
    const source = new EventSource(url)
    sourceRef.current = source

    source.addEventListener('progress', (e) => {
      const data = JSON.parse((e as MessageEvent).data) as BoardProgress
      setBoards((prev) => {
        const idx = prev.findIndex((b) => b.board === data.board)
        if (idx === -1) return [...prev, data]
        const next = [...prev]
        next[idx] = data
        return next
      })
      // Show partial results as each source completes
      if (data.status === 'done' || data.status === 'cached') {
        onPartialUpdate?.()
      }
    })

    source.addEventListener('complete', () => {
      setRunning(false)
      source.close()
      sourceRef.current = null
      onComplete()
    })

    source.addEventListener('error', () => {
      setRunning(false)
      source.close()
      sourceRef.current = null
      onComplete()
    })
  }

  const doneCount = boards.filter((b) => b.status !== 'running').length
  const progressPct =
    boards.length > 0 ? Math.round((doneCount / boards.length) * 100) : 0

  return (
    <div className="bg-card rounded-lg shadow p-4">
      <div className="flex items-center justify-between mb-2">
        <h2 className="font-semibold text-navy">Job Search</h2>
        <div className="flex gap-2">
          <button
            type="button"
            disabled={running}
            onClick={() => start(false)}
            className="px-3 py-1.5 text-sm font-medium rounded-md bg-accent text-white hover:bg-accent/90 disabled:opacity-50"
          >
            {running ? 'Searching...' : 'Start New Search'}
          </button>
          <button
            type="button"
            disabled={running}
            onClick={() => start(true)}
            className="px-3 py-1.5 text-sm font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            Force Refresh
          </button>
          {running && (
            <button
              type="button"
              onClick={stop}
              className="px-3 py-1.5 text-sm font-medium rounded-md border border-danger text-danger hover:bg-danger/5"
            >
              Stop Search
            </button>
          )}
        </div>
      </div>

      {running && (
        <div className="mb-2">
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span>
              {doneCount} of {boards.length || '…'} sources complete
            </span>
            {boards.length > 0 && <span>{progressPct}%</span>}
          </div>
          <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-accent rounded-full transition-all duration-500"
              style={{ width: boards.length === 0 ? '4%' : `${progressPct}%` }}
            />
          </div>
        </div>
      )}

      {boards.length > 0 && (
        <div className="flex flex-wrap gap-2 text-xs mt-1">
          {boards.map((b) => (
            <span
              key={b.board}
              className={`px-2 py-1 rounded-md border ${
                b.status === 'error'
                  ? 'border-danger/40 text-danger bg-danger/5'
                  : b.status === 'done' || b.status === 'cached'
                  ? 'border-success/30 text-success bg-success/5'
                  : 'border-gray-200 text-gray-500 bg-gray-50'
              }`}
              title={b.error}
            >
              {STATUS_ICON[b.status]} {b.board}{' '}
              {b.status === 'done' || b.status === 'cached' ? `(${b.count})` : ''}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}

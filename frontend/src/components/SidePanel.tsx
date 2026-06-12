import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { AutomationStatus } from '../api/client'

interface Props {
  sessionId: string
  onClose: () => void
}

const STATUS_LABELS: Record<string, string> = {
  starting: 'Starting browser…',
  running: 'Running…',
  paused: 'Waiting for your input',
  completed: 'Completed',
  error: 'Error',
}

export default function SidePanel({ sessionId, onClose }: Props) {
  const [status, setStatus] = useState<AutomationStatus | null>(null)
  const [answer, setAnswer] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    let active = true
    const poll = async () => {
      try {
        const data = await api.get<AutomationStatus>(`/automation/${sessionId}/status`)
        if (active) setStatus(data)
      } catch {
        // ignore transient polling errors
      }
    }
    poll()
    const interval = setInterval(poll, 1500)
    return () => {
      active = false
      clearInterval(interval)
    }
  }, [sessionId])

  const submitAnswer = async () => {
    setSubmitting(true)
    try {
      await api.post(`/automation/${sessionId}/answer`, { answer })
      setAnswer('')
    } finally {
      setSubmitting(false)
    }
  }

  const isDone = status?.status === 'completed' || status?.status === 'error'

  return (
    <div className="fixed inset-y-0 right-0 w-full sm:w-96 bg-card shadow-2xl border-l border-gray-200 z-50 flex flex-col">
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <h2 className="font-semibold text-navy">Playwright Auto-Apply</h2>
        <button type="button" onClick={onClose} className="text-gray-400 hover:text-gray-600 text-sm">
          ✕ Close
        </button>
      </div>

      <div className="p-4 space-y-3 overflow-y-auto flex-1">
        {!status && <p className="text-sm text-gray-500">Connecting…</p>}

        {status && (
          <>
            <div className="text-sm">
              <span className="font-medium text-navy">ATS detected:</span> {status.ats}
            </div>
            <div className="text-sm">
              <span className="font-medium text-navy">Status:</span>{' '}
              {STATUS_LABELS[status.status] ?? status.status}
            </div>
            <p className="text-xs text-gray-500">
              A visible browser window has opened. You can interact with it directly at any time.
            </p>

            {status.status === 'paused' && status.pending_question && (
              <div className="border border-accent/30 bg-accent/5 rounded-md p-3 space-y-2">
                <p className="text-sm font-medium text-navy">{status.pending_question}</p>
                <textarea
                  className="border border-gray-300 rounded-md px-2 py-1 text-sm w-full"
                  rows={2}
                  value={answer}
                  onChange={(e) => setAnswer(e.target.value)}
                  placeholder="Type your response…"
                />
                <button
                  type="button"
                  onClick={submitAnswer}
                  disabled={submitting}
                  className="px-3 py-1.5 text-xs font-medium rounded-md bg-accent text-white hover:bg-accent/90 disabled:opacity-50"
                >
                  Send
                </button>
              </div>
            )}

            {status.status === 'error' && status.error_message && (
              <p className="text-sm text-danger">{status.error_message}</p>
            )}

            {status.confirmation_text && (
              <p className="text-sm text-gray-700">{status.confirmation_text}</p>
            )}

            {status.screenshot_path && (
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Confirmation screenshot</p>
                <img
                  src={status.screenshot_path}
                  alt="Confirmation screenshot"
                  className="rounded-md border border-gray-200 w-full"
                />
              </div>
            )}

            {isDone && (
              <button
                type="button"
                onClick={onClose}
                className="px-3 py-1.5 text-sm font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
              >
                Done
              </button>
            )}
          </>
        )}
      </div>
    </div>
  )
}

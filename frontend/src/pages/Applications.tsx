import { useState } from 'react'
import { BASE } from '../api/client'
import JFBadge from '../components/JFBadge'
import { useApplications } from '../hooks/useApplications'

const STATUS_OPTIONS = ['Applied', 'Phone Screen', 'Interview', 'Offer', 'Rejected', 'Withdrew']

const STATUS_COLORS: Record<string, string> = {
  Applied: 'bg-gray-50',
  'Phone Screen': 'bg-blue-50',
  Interview: 'bg-amber-50',
  Offer: 'bg-green-50',
  Rejected: 'bg-red-50',
  Withdrew: 'bg-gray-100',
}

const STATUS_TEXT_COLORS: Record<string, string> = {
  Applied: 'text-gray-700',
  'Phone Screen': 'text-blue-700',
  Interview: 'text-amber-700',
  Offer: 'text-green-700',
  Rejected: 'text-red-700',
  Withdrew: 'text-gray-500',
}

export default function Applications() {
  const { applications, loading, error, updateApplication } = useApplications()
  const [statusFilter, setStatusFilter] = useState('')
  const [notesDraft, setNotesDraft] = useState<Record<number, string>>({})

  const filtered = statusFilter ? applications.filter((a) => a.status === statusFilter) : applications

  const exportCsv = () => {
    const params = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : ''
    window.location.href = `${BASE}/applications/export${params}`
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-navy flex items-center gap-2">
          <JFBadge size={26} />
          Applications
        </h1>
        <div className="flex items-center gap-2">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="border border-gray-300 rounded-md px-2 py-1.5 text-sm"
          >
            <option value="">All statuses</option>
            {STATUS_OPTIONS.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={exportCsv}
            className="px-3 py-1.5 text-sm font-medium rounded-md bg-accent text-white hover:bg-accent/90"
          >
            Export CSV
          </button>
        </div>
      </div>

      {error && <p className="text-danger text-sm">{error}</p>}
      {loading && <p className="text-gray-500 text-sm">Loading applications...</p>}
      {!loading && filtered.length === 0 && <p className="text-gray-500 text-sm">No applications yet.</p>}

      {filtered.length > 0 && (
        <div className="overflow-x-auto bg-card rounded-lg shadow">
          <table className="min-w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-gray-500 uppercase border-b border-gray-200">
                <th className="px-3 py-2">Job Title</th>
                <th className="px-3 py-2">Company</th>
                <th className="px-3 py-2">Source</th>
                <th className="px-3 py-2">Date Applied</th>
                <th className="px-3 py-2">How Applied</th>
                <th className="px-3 py-2">Salary Range</th>
                <th className="px-3 py-2">Status</th>
                <th className="px-3 py-2">Notes</th>
                <th className="px-3 py-2">Link</th>
                <th className="px-3 py-2">Screenshot</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((a) => (
                <tr key={a.id} className={`border-b border-gray-100 ${STATUS_COLORS[a.status] ?? ''}`}>
                  <td className="px-3 py-2 font-medium text-navy">{a.job?.title}</td>
                  <td className="px-3 py-2">{a.job?.company}</td>
                  <td className="px-3 py-2">{a.job?.source_board}</td>
                  <td className="px-3 py-2 whitespace-nowrap">
                    {new Date(a.date_applied).toLocaleDateString()}
                  </td>
                  <td className="px-3 py-2">{a.method}</td>
                  <td className="px-3 py-2">{a.salary_range_applied || '—'}</td>
                  <td className="px-3 py-2">
                    <select
                      value={a.status}
                      onChange={(e) => updateApplication(a.id, { status: e.target.value })}
                      className={`border border-gray-300 rounded-md px-2 py-1 text-xs font-medium ${STATUS_TEXT_COLORS[a.status] ?? ''}`}
                    >
                      {STATUS_OPTIONS.map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-3 py-2 min-w-[160px]">
                    <input
                      className="border border-gray-300 rounded-md px-2 py-1 text-xs w-full"
                      value={notesDraft[a.id] ?? a.notes}
                      onChange={(e) => setNotesDraft((prev) => ({ ...prev, [a.id]: e.target.value }))}
                      onBlur={(e) => updateApplication(a.id, { notes: e.target.value })}
                    />
                  </td>
                  <td className="px-3 py-2">
                    {a.job?.url && (
                      <a
                        href={a.job.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-accent hover:underline"
                      >
                        Open
                      </a>
                    )}
                  </td>
                  <td className="px-3 py-2">
                    {a.screenshot_path ? (
                      <a
                        href={a.screenshot_path}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-accent hover:underline"
                      >
                        View
                      </a>
                    ) : (
                      '—'
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

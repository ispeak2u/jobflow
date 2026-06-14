import { useState } from 'react'
import type { Job } from '../api/client'
import { boardFaviconUrl, formatDaysAgo, formatSalary } from '../utils'

interface Props {
  job: Job
  onUpdateStatus: (jobId: number, status: string) => void
  onMarkApplied: (jobId: number, payload: { salary_range_applied: string; notes: string; method: string }) => void
  onApplyPlaywright?: (job: Job) => void
  selectable?: boolean
  selected?: boolean
  onToggleSelect?: (jobId: number) => void
  savedAt?: string | null
  userNeedsSponsorship?: boolean
}

function getLocationBadge(location: string) {
  const loc = (location || '').toLowerCase()
  if (loc.includes('hybrid')) {
    return { label: '🏢 Hybrid', cls: 'bg-orange-50 text-orange-700 border-orange-200' }
  }
  if (loc.includes('remote')) {
    return { label: '🌐 Remote', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' }
  }
  return { label: '🏙️ Onsite', cls: 'bg-sky-50 text-sky-700 border-sky-200' }
}

function hasNoSponsorshipText(job: Job): boolean {
  const text = `${job.title} ${job.description || ''} ${job.location}`.toLowerCase()
  return (
    text.includes('no sponsorship') ||
    text.includes('will not sponsor') ||
    text.includes('cannot sponsor') ||
    text.includes('sponsorship not available') ||
    text.includes('not able to sponsor')
  )
}

export default function JobCard({
  job,
  onUpdateStatus,
  onMarkApplied,
  onApplyPlaywright,
  selectable,
  selected,
  onToggleSelect,
  savedAt,
  userNeedsSponsorship,
}: Props) {
  const [opened, setOpened] = useState(false)
  const [showMarkForm, setShowMarkForm] = useState(false)
  const [salary, setSalary] = useState(job.salary_raw !== 'Not Listed' ? job.salary_raw : '')
  const [notes, setNotes] = useState('')

  const locationBadge = getLocationBadge(job.location)
  const showSponsorshipWarning = userNeedsSponsorship && hasNoSponsorshipText(job)

  const openLink = () => {
    window.open(job.url, '_blank', 'noopener,noreferrer')
    setOpened(true)
  }

  const submitMarkApplied = () => {
    onMarkApplied(job.id, { salary_range_applied: salary, notes, method: 'external_link' })
    setShowMarkForm(false)
  }

  return (
    <div className="bg-card rounded-lg shadow p-4 flex flex-col gap-2">
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-start gap-2">
          {selectable && (
            <input
              type="checkbox"
              className="mt-1.5"
              checked={!!selected}
              onChange={() => onToggleSelect?.(job.id)}
            />
          )}
          <div>
            <h3 className="font-bold text-navy leading-tight">{job.title}</h3>
            <p className="text-sm text-gray-600">{job.company}</p>
          </div>
        </div>
        <div className="flex items-center gap-1 text-xs text-gray-500 shrink-0">
          <img src={boardFaviconUrl(job.source_board)} alt="" className="w-4 h-4" />
          {job.source_board}
        </div>
      </div>

      <div className="flex flex-wrap gap-3 text-sm text-gray-600">
        <span>📍 {job.location || 'Remote'}</span>
        <span>💰 {formatSalary(job.salary_min, job.salary_max, job.salary_raw)}</span>
        <span>🗓 {formatDaysAgo(job.date_posted || job.date_scraped)}</span>
        {savedAt && <span>📌 Saved {formatDaysAgo(savedAt)}</span>}
      </div>

      {/* Location + sponsorship badges */}
      <div className="flex flex-wrap gap-1">
        <span className={`text-xs px-2 py-0.5 rounded-full border ${locationBadge.cls}`}>
          {locationBadge.label}
        </span>
        {showSponsorshipWarning && (
          <span className="text-xs px-2 py-0.5 rounded-full border bg-yellow-50 text-yellow-700 border-yellow-200 font-medium">
            ⚠️ No Sponsorship
          </span>
        )}
      </div>

      <a
        href={job.url}
        target="_blank"
        rel="noopener noreferrer"
        className="text-accent text-sm font-medium hover:underline"
      >
        View original posting →
      </a>

      {!opened && (
        <div className="flex flex-wrap gap-2 mt-1">
          <button
            type="button"
            onClick={() => onApplyPlaywright?.(job)}
            className="px-3 py-1.5 text-xs font-medium rounded-md bg-navy text-white hover:bg-navy/90"
          >
            Apply via Playwright
          </button>
          <button
            type="button"
            onClick={openLink}
            className="px-3 py-1.5 text-xs font-medium rounded-md bg-accent text-white hover:bg-accent/90"
          >
            Open Link
          </button>
          <button
            type="button"
            onClick={() => onUpdateStatus(job.id, 'saved')}
            className="px-3 py-1.5 text-xs font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
          >
            Save for Later
          </button>
          <button
            type="button"
            onClick={() => onUpdateStatus(job.id, 'skipped')}
            className="px-3 py-1.5 text-xs font-medium rounded-md border border-gray-300 text-gray-500 hover:bg-gray-50"
          >
            Skip
          </button>
        </div>
      )}

      {opened && !showMarkForm && (
        <div className="flex flex-wrap gap-2 mt-1">
          <button
            type="button"
            onClick={() => setShowMarkForm(true)}
            className="px-3 py-1.5 text-xs font-medium rounded-md bg-success text-white hover:bg-success/90"
          >
            ✓ Mark as Applied
          </button>
          <button
            type="button"
            onClick={() => onUpdateStatus(job.id, 'not_interested')}
            className="px-3 py-1.5 text-xs font-medium rounded-md bg-danger text-white hover:bg-danger/90"
          >
            ✗ Not Interested
          </button>
          <button
            type="button"
            onClick={() => onUpdateStatus(job.id, 'saved')}
            className="px-3 py-1.5 text-xs font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
          >
            Save for Later
          </button>
        </div>
      )}

      {showMarkForm && (
        <div className="mt-1 border border-gray-200 rounded-md p-3 space-y-2 bg-gray-50">
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1">Salary range applied to</label>
            <input
              className="border border-gray-300 rounded-md px-2 py-1 text-sm w-full"
              value={salary}
              onChange={(e) => setSalary(e.target.value)}
              placeholder="e.g. $80,000 - $95,000"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1">Notes (optional)</label>
            <textarea
              className="border border-gray-300 rounded-md px-2 py-1 text-sm w-full"
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={submitMarkApplied}
              className="px-3 py-1.5 text-xs font-medium rounded-md bg-success text-white hover:bg-success/90"
            >
              Confirm Applied
            </button>
            <button
              type="button"
              onClick={() => setShowMarkForm(false)}
              className="px-3 py-1.5 text-xs font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

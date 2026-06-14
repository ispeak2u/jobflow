import { useState } from 'react'
import { api } from '../api/client'
import JFBadge from '../components/JFBadge'
import JobCard from '../components/JobCard'
import { useJobs } from '../hooks/useJobs'

export default function SavedJobs() {
  const { jobs, loading, error, reload, updateStatus, setJobs } = useJobs({ status: 'saved', sort: 'recent' })
  const [selected, setSelected] = useState<Set<number>>(new Set())

  const toggleSelect = (jobId: number) => {
    setSelected((prev) => {
      const next = new Set(prev)
      if (next.has(jobId)) next.delete(jobId)
      else next.add(jobId)
      return next
    })
  }

  const markApplied = async (
    jobId: number,
    payload: { salary_range_applied: string; notes: string; method: string },
  ) => {
    await api.post(`/jobs/${jobId}/mark-applied`, payload)
    setJobs((prev) => prev.filter((j) => j.id !== jobId))
  }

  const removeSelected = async () => {
    if (selected.size === 0) return
    await api.post('/jobs/bulk-status', { job_ids: Array.from(selected), status: 'skipped' })
    setSelected(new Set())
    reload()
  }

  const archiveOld = async () => {
    await api.post('/jobs/archive-old', { status: 'saved', older_than_days: 7 })
    reload()
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-navy flex items-center gap-2">
          <JFBadge size={26} />
          Saved Jobs
        </h1>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={removeSelected}
            disabled={selected.size === 0}
            className="px-3 py-1.5 text-sm font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            Remove Selected ({selected.size})
          </button>
          <button
            type="button"
            onClick={archiveOld}
            className="px-3 py-1.5 text-sm font-medium rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
          >
            Archive All Older Than 7 Days
          </button>
        </div>
      </div>

      {error && <p className="text-danger text-sm">{error}</p>}
      {loading && <p className="text-gray-500 text-sm">Loading saved jobs...</p>}
      {!loading && jobs.length === 0 && <p className="text-gray-500 text-sm">No saved jobs yet.</p>}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {jobs.map((job) => (
          <JobCard
            key={job.id}
            job={job}
            onUpdateStatus={updateStatus}
            onMarkApplied={markApplied}
            selectable
            selected={selected.has(job.id)}
            onToggleSelect={toggleSelect}
            savedAt={job.status_updated_at}
          />
        ))}
      </div>
    </div>
  )
}

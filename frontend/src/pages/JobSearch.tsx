import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { AutomationStatus, Job } from '../api/client'
import FilterBar from '../components/FilterBar'
import JFBadge from '../components/JFBadge'
import JobCard from '../components/JobCard'
import ProgressPanel from '../components/ProgressPanel'
import SidePanel from '../components/SidePanel'
import { useJobs } from '../hooks/useJobs'
import type { JobFilters } from '../hooks/useJobs'
import { useProfile } from '../hooks/useProfile'

export default function JobSearch() {
  const [filters, setFilters] = useState<JobFilters>({ status: 'new', sort: 'recent', location_type: 'Remote Only' })
  const { jobs, loading, error, reload, softReload, updateStatus, setJobs } = useJobs(filters)
  const [sourceBoards, setSourceBoards] = useState<string[]>([])
  const [automationSessionId, setAutomationSessionId] = useState<string | null>(null)
  const { profile } = useProfile()

  const userNeedsSponsorship = profile?.work_auth?.includes('Requires Sponsorship') ?? false

  useEffect(() => {
    api.get<string[]>('/jobs/sources').then(setSourceBoards).catch(() => {})
  }, [])

  const markApplied = async (
    jobId: number,
    payload: { salary_range_applied: string; notes: string; method: string },
  ) => {
    await api.post(`/jobs/${jobId}/mark-applied`, payload)
    setJobs((prev) => prev.filter((j) => j.id !== jobId))
  }

  const handleSearchComplete = () => {
    reload()
    api.get<string[]>('/jobs/sources').then(setSourceBoards).catch(() => {})
  }

  const applyViaPlaywright = async (job: Job) => {
    const session = await api.post<AutomationStatus>('/automation/start', { job_id: job.id })
    setAutomationSessionId(session.session_id)
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold text-navy flex items-center gap-2">
        <JFBadge size={26} />
        Job Search
      </h1>

      <ProgressPanel onComplete={handleSearchComplete} onPartialUpdate={softReload} />

      <FilterBar filters={filters} onChange={setFilters} sourceBoards={sourceBoards} />

      {error && <p className="text-danger text-sm">{error}</p>}
      {loading && <p className="text-gray-500 text-sm">Loading jobs...</p>}
      {!loading && jobs.length === 0 && (
        <p className="text-gray-500 text-sm">
          No jobs found. Try "Start New Search" above to scrape for remote TA roles.
        </p>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {jobs.map((job: Job) => (
          <JobCard
            key={job.id}
            job={job}
            onUpdateStatus={updateStatus}
            onMarkApplied={markApplied}
            onApplyPlaywright={applyViaPlaywright}
            userNeedsSponsorship={userNeedsSponsorship}
          />
        ))}
      </div>

      {automationSessionId && (
        <SidePanel sessionId={automationSessionId} onClose={() => setAutomationSessionId(null)} />
      )}
    </div>
  )
}

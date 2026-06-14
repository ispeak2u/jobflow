import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api/client'
import type { Job } from '../api/client'

export interface JobFilters {
  status?: string
  source_board?: string
  date_posted?: string
  min_salary?: number
  max_salary?: number
  search?: string
  sort?: string
  location_type?: string
}

function matchesLocationType(location: string, locationType?: string): boolean {
  if (!locationType || locationType === 'All Locations') return true
  const loc = (location || '').toLowerCase()
  const isRemote = loc.includes('remote')
  const isHybrid = loc.includes('hybrid')
  switch (locationType) {
    case 'Remote Only': return isRemote && !isHybrid
    case 'Hybrid': return isHybrid
    case 'Onsite': return !isRemote && !isHybrid
    case 'Remote + Hybrid': return isRemote || isHybrid
    default: return true
  }
}

function buildQuery(filters: Omit<JobFilters, 'location_type'>): string {
  const params = new URLSearchParams()
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.set(key, String(value))
    }
  })
  const qs = params.toString()
  return qs ? `?${qs}` : ''
}

export function useJobs(filters: JobFilters) {
  const [rawJobs, setRawJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const { location_type: locType, ...serverFilters } = filters
  const query = buildQuery(serverFilters)

  // Client-side location filter applied over server results
  const jobs = useMemo(
    () => rawJobs.filter((j) => matchesLocationType(j.location, locType)),
    [rawJobs, locType],
  )

  const reload = useCallback(async () => {
    setLoading(true)
    try {
      const data = await api.get<Job[]>(`/jobs${query}`)
      setRawJobs(data)
      setError(null)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [query])

  // Silent reload — updates the list without showing the loading spinner
  const softReload = useCallback(async () => {
    try {
      const data = await api.get<Job[]>(`/jobs${query}`)
      setRawJobs(data)
    } catch {
      // intentionally silent
    }
  }, [query])

  useEffect(() => {
    reload()
  }, [reload])

  const updateStatus = useCallback(async (jobId: number, status: string) => {
    await api.patch(`/jobs/${jobId}/status`, { status })
    setRawJobs((prev) => prev.filter((j) => j.id !== jobId))
  }, [])

  return { jobs, loading, error, reload, softReload, updateStatus, setJobs: setRawJobs }
}

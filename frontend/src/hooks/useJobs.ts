import { useCallback, useEffect, useState } from 'react'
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
}

function buildQuery(filters: JobFilters): string {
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
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const query = buildQuery(filters)

  const reload = useCallback(async () => {
    setLoading(true)
    try {
      const data = await api.get<Job[]>(`/jobs${query}`)
      setJobs(data)
      setError(null)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [query])

  useEffect(() => {
    reload()
  }, [reload])

  const updateStatus = useCallback(async (jobId: number, status: string) => {
    await api.patch(`/jobs/${jobId}/status`, { status })
    setJobs((prev) => prev.filter((j) => j.id !== jobId))
  }, [])

  return { jobs, loading, error, reload, updateStatus, setJobs }
}

import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import type { Application } from '../api/client'

export function useApplications() {
  const [applications, setApplications] = useState<Application[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const reload = useCallback(async () => {
    setLoading(true)
    try {
      const data = await api.get<Application[]>('/applications')
      setApplications(data)
      setError(null)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    reload()
  }, [reload])

  const updateApplication = useCallback(
    async (id: number, payload: { status?: string; notes?: string; salary_range_applied?: string }) => {
      const updated = await api.patch<Application>(`/applications/${id}`, payload)
      setApplications((prev) => prev.map((a) => (a.id === id ? { ...a, ...updated } : a)))
    },
    [],
  )

  return { applications, loading, error, reload, updateApplication }
}

import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import type { DashboardStats } from '../api/client'

export function useDashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const reload = useCallback(async () => {
    setLoading(true)
    try {
      const data = await api.get<DashboardStats>('/dashboard/stats')
      setStats(data)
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

  return { stats, loading, error, reload }
}

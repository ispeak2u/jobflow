const BOARD_DOMAINS: Record<string, string> = {
  LinkedIn: 'linkedin.com',
  Indeed: 'indeed.com',
  ZipRecruiter: 'ziprecruiter.com',
  Glassdoor: 'glassdoor.com',
  RemoteOK: 'remoteok.com',
  'We Work Remotely': 'weworkremotely.com',
  FlexJobs: 'flexjobs.com',
  'Jobright.ai': 'jobright.ai',
  Wellfound: 'wellfound.com',
  'Google Jobs': 'google.com',
  Greenhouse: 'greenhouse.io',
  Lever: 'lever.co',
}

export function boardFaviconUrl(board: string): string {
  const domain = BOARD_DOMAINS[board] || 'example.com'
  return `https://www.google.com/s2/favicons?domain=${domain}&sz=32`
}

export function formatDaysAgo(dateStr: string | null): string {
  if (!dateStr) return 'Unknown'
  const date = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const days = Math.floor(diffMs / (1000 * 60 * 60 * 24))
  if (days <= 0) return 'Today'
  if (days === 1) return '1 day ago'
  return `${days} days ago`
}

export function formatSalary(min: number | null, max: number | null, raw: string): string {
  if (raw && raw !== 'Not Listed') return raw
  if (min && max && min !== max) return `$${min.toLocaleString()} - $${max.toLocaleString()}`
  if (min) return `$${min.toLocaleString()}`
  return 'Not Listed'
}

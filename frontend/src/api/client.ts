const BASE = '/api'

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`${res.status} ${res.statusText}: ${text}`)
  }
  if (res.status === 204) return undefined as T
  const contentType = res.headers.get('content-type') || ''
  if (contentType.includes('application/json')) return res.json()
  return undefined as T
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'POST', body: body !== undefined ? JSON.stringify(body) : undefined }),
  put: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PUT', body: body !== undefined ? JSON.stringify(body) : undefined }),
  patch: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PATCH', body: body !== undefined ? JSON.stringify(body) : undefined }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
}

export { BASE }

// ---------- Types ----------
export interface Job {
  id: number
  title: string
  company: string
  location: string
  salary_min: number | null
  salary_max: number | null
  salary_raw: string
  url: string
  source_board: string
  description: string
  date_posted: string | null
  date_scraped: string
  status: string
  status_updated_at: string
  remote_confirmed: boolean
}

export interface Application {
  id: number
  job_id: number
  date_applied: string
  method: string
  salary_range_applied: string
  status: string
  notes: string
  screenshot_path: string | null
  confirmation_text: string
  job: Job
}

export interface ScreeningAnswer {
  id: number
  question_pattern: string
  answer: string
}

export interface Resume {
  id: number
  label: string
  filename: string
  filepath: string
  uploaded_at: string
}

export interface UserProfile {
  id: number
  name: string
  email: string
  phone: string
  linkedin_url: string
  location: string
  work_auth: string
  salary_min: number | null
  resume_default_path: string | null
  target_titles: string[]
  excluded_companies: string[]
  screening_answers: ScreeningAnswer[]
  resumes: Resume[]
}

export interface AutomationStatus {
  session_id: string
  job_id: number
  ats: string
  status: 'starting' | 'running' | 'paused' | 'completed' | 'error'
  pending_question: string | null
  confirmation_text: string
  screenshot_path: string | null
  error_message: string | null
}

export interface DashboardStats {
  jobs_last_scrape: number
  last_scrape_at: string | null
  new_jobs_since_last_visit: number
  applications_this_week: number
  applications_this_month: number
  applications_all_time: number
  status_breakdown: Record<string, number>
  top_companies: { company: string; count: number }[]
  application_streak_days: number
}

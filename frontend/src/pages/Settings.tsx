import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api, BASE } from '../api/client'
import type { Resume, ScreeningAnswer, UserProfile } from '../api/client'
import { useProfile } from '../hooks/useProfile'

function TagListEditor({
  label,
  items,
  onChange,
  placeholder,
}: {
  label: string
  items: string[]
  onChange: (items: string[]) => void
  placeholder: string
}) {
  const [draft, setDraft] = useState('')

  const add = () => {
    const value = draft.trim()
    if (!value || items.includes(value)) return
    onChange([...items, value])
    setDraft('')
  }

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <div className="flex flex-wrap gap-2 mb-2">
        {items.map((item) => (
          <span
            key={item}
            className="inline-flex items-center gap-1 bg-accent/10 text-accent text-sm px-2 py-1 rounded-md"
          >
            {item}
            <button
              type="button"
              className="text-accent/70 hover:text-danger"
              onClick={() => onChange(items.filter((i) => i !== item))}
            >
              ×
            </button>
          </span>
        ))}
        {items.length === 0 && <span className="text-sm text-gray-400">None</span>}
      </div>
      <div className="flex gap-2">
        <input
          className="border border-gray-300 rounded-md px-3 py-1.5 text-sm flex-1"
          placeholder={placeholder}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              add()
            }
          }}
        />
        <button
          type="button"
          onClick={add}
          className="px-3 py-1.5 text-sm rounded-md bg-navy text-white hover:bg-navy/90"
        >
          Add
        </button>
      </div>
    </div>
  )
}

function ScreeningAnswers({ answers, onReload }: { answers: ScreeningAnswer[]; onReload: () => void }) {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')

  const add = async () => {
    if (!question.trim() || !answer.trim()) return
    await api.post('/profile/screening-answers', { question_pattern: question, answer })
    setQuestion('')
    setAnswer('')
    onReload()
  }

  const remove = async (id: number) => {
    await api.delete(`/profile/screening-answers/${id}`)
    onReload()
  }

  const updateAnswer = async (item: ScreeningAnswer, value: string) => {
    await api.put(`/profile/screening-answers/${item.id}`, {
      question_pattern: item.question_pattern,
      answer: value,
    })
    onReload()
  }

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">
        Standard Screening Q&amp;A (used by Playwright auto-fill)
      </label>
      <div className="space-y-2 mb-3">
        {answers.map((item) => (
          <div key={item.id} className="flex gap-2 items-center">
            <span className="flex-1 text-sm text-gray-600 truncate">{item.question_pattern}</span>
            <input
              className="border border-gray-300 rounded-md px-2 py-1 text-sm w-48"
              defaultValue={item.answer}
              onBlur={(e) => updateAnswer(item, e.target.value)}
            />
            <button type="button" className="text-danger text-sm" onClick={() => remove(item.id)}>
              Remove
            </button>
          </div>
        ))}
        {answers.length === 0 && <p className="text-sm text-gray-400">No screening answers saved yet.</p>}
      </div>
      <div className="flex gap-2">
        <input
          className="border border-gray-300 rounded-md px-3 py-1.5 text-sm flex-1"
          placeholder="Question pattern (e.g. authorized to work)"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <input
          className="border border-gray-300 rounded-md px-3 py-1.5 text-sm w-40"
          placeholder="Answer (e.g. Yes)"
          value={answer}
          onChange={(e) => setAnswer(e.target.value)}
        />
        <button
          type="button"
          onClick={add}
          className="px-3 py-1.5 text-sm rounded-md bg-navy text-white hover:bg-navy/90"
        >
          Add
        </button>
      </div>
    </div>
  )
}

function ResumesEditor({
  resumes,
  defaultPath,
  onSetDefault,
  onReload,
}: {
  resumes: Resume[]
  defaultPath: string | null
  onSetDefault: (path: string) => void
  onReload: () => void
}) {
  const [label, setLabel] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)

  const upload = async () => {
    if (!file || !label.trim()) return
    setUploading(true)
    try {
      const form = new FormData()
      form.append('file', file)
      const res = await fetch(`${BASE}/profile/resumes?label=${encodeURIComponent(label)}`, {
        method: 'POST',
        body: form,
      })
      if (!res.ok) throw new Error(await res.text())
      setLabel('')
      setFile(null)
      onReload()
    } finally {
      setUploading(false)
    }
  }

  const remove = async (id: number) => {
    await api.delete(`/profile/resumes/${id}`)
    onReload()
  }

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">Resumes</label>
      <div className="space-y-2 mb-3">
        {resumes.map((r) => (
          <div key={r.id} className="flex gap-2 items-center text-sm">
            <input
              type="radio"
              name="default-resume"
              checked={defaultPath === r.filepath}
              onChange={() => onSetDefault(r.filepath)}
            />
            <span className="flex-1">
              {r.label} <span className="text-gray-400">({r.filename})</span>
            </span>
            {defaultPath === r.filepath && (
              <span className="text-xs text-success font-medium">Default</span>
            )}
            <button type="button" className="text-danger" onClick={() => remove(r.id)}>
              Remove
            </button>
          </div>
        ))}
        {resumes.length === 0 && <p className="text-sm text-gray-400">No resumes uploaded yet.</p>}
      </div>
      <div className="flex gap-2 items-center">
        <input
          className="border border-gray-300 rounded-md px-3 py-1.5 text-sm w-40"
          placeholder="Label (e.g. TA Generalist)"
          value={label}
          onChange={(e) => setLabel(e.target.value)}
        />
        <input
          type="file"
          className="text-sm flex-1"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        />
        <button
          type="button"
          disabled={uploading}
          onClick={upload}
          className="px-3 py-1.5 text-sm rounded-md bg-navy text-white hover:bg-navy/90 disabled:opacity-50"
        >
          {uploading ? 'Uploading...' : 'Upload'}
        </button>
      </div>
    </div>
  )
}

function TitleExpansionPanel() {
  const [streaming, setStreaming] = useState(false)
  const [output, setOutput] = useState('')
  const [titles, setTitles] = useState<string[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  const run = () => {
    setStreaming(true)
    setOutput('')
    setTitles(null)
    setError(null)

    const source = new EventSource(`${BASE}/search/expand-titles/stream`)
    source.addEventListener('chunk', (e) => {
      const data = JSON.parse((e as MessageEvent).data)
      setOutput((prev) => prev + data.text)
    })
    source.addEventListener('done', (e) => {
      const data = JSON.parse((e as MessageEvent).data)
      setTitles(data.titles)
      setStreaming(false)
      source.close()
    })
    source.addEventListener('error', (e) => {
      const msg = (e as MessageEvent).data
      setError(msg ? JSON.parse(msg).message : 'Connection error')
      setStreaming(false)
      source.close()
    })
  }

  return (
    <div className="bg-card rounded-lg shadow p-5">
      <div className="flex items-center justify-between mb-2">
        <label className="block text-sm font-medium text-gray-700">
          AI Title Expansion (Claude)
        </label>
        <button
          type="button"
          onClick={run}
          disabled={streaming}
          className="px-3 py-1.5 text-sm rounded-md bg-navy text-white hover:bg-navy/90 disabled:opacity-50"
        >
          {streaming ? 'Generating...' : 'Regenerate Expanded Titles'}
        </button>
      </div>
      <p className="text-sm text-gray-500 mb-2">
        Uses your Target Job Titles above to generate a wider list of related titles for scraping.
      </p>
      {error && <p className="text-sm text-danger mb-2">{error}</p>}
      {output && (
        <pre className="text-xs bg-gray-50 border border-gray-200 rounded-md p-3 max-h-48 overflow-auto whitespace-pre-wrap">
          {output}
        </pre>
      )}
      {titles && (
        <div className="flex flex-wrap gap-2 mt-2">
          {titles.map((t) => (
            <span key={t} className="bg-success/10 text-success text-xs px-2 py-1 rounded-md">
              {t}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}

export default function Settings() {
  const { profile, loading, reload } = useProfile()
  const [form, setForm] = useState<UserProfile | null>(null)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    if (profile) setForm(profile)
  }, [profile])

  if (loading || !form) {
    return <p className="text-gray-500">Loading profile...</p>
  }

  const field = (key: keyof UserProfile, label: string, type = 'text') => (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <input
        type={type}
        className="border border-gray-300 rounded-md px-3 py-1.5 text-sm w-full"
        value={(form[key] as string | number | null) ?? ''}
        onChange={(e) =>
          setForm({
            ...form,
            [key]: type === 'number' ? (e.target.value === '' ? null : Number(e.target.value)) : e.target.value,
          })
        }
      />
    </div>
  )

  const save = async (e: FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setSaved(false)
    try {
      await api.put('/profile', {
        name: form.name,
        email: form.email,
        phone: form.phone,
        linkedin_url: form.linkedin_url,
        location: form.location,
        work_auth: form.work_auth,
        salary_min: form.salary_min,
        resume_default_path: form.resume_default_path,
        target_titles: form.target_titles,
        excluded_companies: form.excluded_companies,
      })
      setSaved(true)
      reload()
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-3xl">
      <h1 className="text-2xl font-semibold text-navy mb-4">Settings</h1>
      <form onSubmit={save} className="space-y-6">
        <div className="bg-card rounded-lg shadow p-5 grid grid-cols-2 gap-4">
          {field('name', 'Full Name')}
          {field('email', 'Email', 'email')}
          {field('phone', 'Phone')}
          {field('linkedin_url', 'LinkedIn URL')}
          {field('location', 'Location')}
          {field('work_auth', 'Work Authorization Status')}
          {field('salary_min', 'Minimum Salary Expectation', 'number')}
        </div>

        <div className="bg-card rounded-lg shadow p-5">
          <ResumesEditor
            resumes={form.resumes}
            defaultPath={form.resume_default_path}
            onSetDefault={(path) => setForm({ ...form, resume_default_path: path })}
            onReload={reload}
          />
        </div>

        <div className="bg-card rounded-lg shadow p-5">
          <ScreeningAnswers answers={form.screening_answers} onReload={reload} />
        </div>

        <div className="bg-card rounded-lg shadow p-5 space-y-4">
          <TagListEditor
            label="Target Job Titles"
            items={form.target_titles}
            onChange={(items) => setForm({ ...form, target_titles: items })}
            placeholder="e.g. Senior Recruiter"
          />
          <TagListEditor
            label="Excluded Companies"
            items={form.excluded_companies}
            onChange={(items) => setForm({ ...form, excluded_companies: items })}
            placeholder="e.g. Acme Corp"
          />
        </div>

        <TitleExpansionPanel />

        <div className="flex items-center gap-3">
          <button
            type="submit"
            disabled={saving}
            className="px-4 py-2 rounded-md bg-accent text-white text-sm font-medium hover:bg-accent/90 disabled:opacity-50"
          >
            {saving ? 'Saving...' : 'Save Settings'}
          </button>
          {saved && <span className="text-success text-sm">Saved!</span>}
        </div>
      </form>
    </div>
  )
}

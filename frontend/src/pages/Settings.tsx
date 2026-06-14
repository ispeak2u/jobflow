import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api, BASE } from '../api/client'
import type { Resume, ScreeningAnswer, UserProfile } from '../api/client'
import JFBadge from '../components/JFBadge'
import { useProfile } from '../hooks/useProfile'

const DEFAULT_SCREENING_QUESTIONS = [
  { question_pattern: 'Are you at least 18 years of age?', answer: 'Yes' },
  { question_pattern: 'Are you legally authorized to work in this country?', answer: 'Yes' },
  { question_pattern: 'Will you now or in the future require sponsorship?', answer: 'No' },
  { question_pattern: 'Are you willing to undergo a background check?', answer: 'Yes' },
  { question_pattern: 'Do you have reliable internet for remote work?', answer: 'Yes' },
  { question_pattern: 'Are you available for video interviews?', answer: 'Yes' },
  { question_pattern: 'Are you a US citizen or permanent resident?', answer: '' },
  { question_pattern: 'What is your desired salary range?', answer: '' },
  { question_pattern: 'Are you willing to work in different time zones?', answer: 'Yes' },
  { question_pattern: 'Do you have experience with ATS systems?', answer: 'Yes' },
]

const LOCATION_OPTIONS = [
  '🌐 Remote Only',
  '🏢 Hybrid',
  '🏙️ Onsite',
  '🌐🏢 Remote + Hybrid',
  '🌐🏢🏙️ All Locations',
]

const WORK_AUTH_OPTIONS = [
  'US Citizen',
  'Green Card Holder',
  'Permanent Resident',
  'H1-B Visa (Requires Sponsorship)',
  'H4 EAD',
  'OPT/CPT (Student Visa)',
  'TN Visa (Canada/Mexico)',
  'O-1 Visa',
  'Refugee/Asylee',
  'Other (specify)',
]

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

type Draft = { id: number | null; question: string; answer: string }

function ScreeningQuestionsManager({
  answers,
  onReload,
  salaryMin,
}: {
  answers: ScreeningAnswer[]
  onReload: () => void
  salaryMin?: number | null
}) {
  const [drafts, setDrafts] = useState<Draft[]>([])
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    setDrafts(answers.map((a) => ({ id: a.id, question: a.question_pattern, answer: a.answer })))
  }, [answers])

  const loadDefaults = async () => {
    const existingLower = answers.map((a) => a.question_pattern.toLowerCase())
    for (const dq of DEFAULT_SCREENING_QUESTIONS) {
      if (!existingLower.includes(dq.question_pattern.toLowerCase())) {
        const answer =
          dq.question_pattern.toLowerCase().includes('salary') && salaryMin
            ? `$${salaryMin.toLocaleString()}+`
            : dq.answer
        await api.post('/profile/screening-answers', { question_pattern: dq.question_pattern, answer })
      }
    }
    onReload()
  }

  const saveAll = async () => {
    setSaving(true)
    setSaved(false)
    try {
      for (const draft of drafts) {
        if (!draft.question.trim()) continue
        if (draft.id !== null) {
          await api.put(`/profile/screening-answers/${draft.id}`, {
            question_pattern: draft.question,
            answer: draft.answer,
          })
        } else {
          await api.post('/profile/screening-answers', {
            question_pattern: draft.question,
            answer: draft.answer,
          })
        }
      }
      setSaved(true)
      onReload()
    } finally {
      setSaving(false)
    }
  }

  const addNew = () => {
    setDrafts([...drafts, { id: null, question: '', answer: '' }])
    setSaved(false)
  }

  const removeDraft = async (index: number) => {
    const draft = drafts[index]
    if (draft.id !== null) {
      await api.delete(`/profile/screening-answers/${draft.id}`)
    }
    setDrafts((prev) => prev.filter((_, i) => i !== index))
  }

  const updateDraft = (index: number, key: 'question' | 'answer', value: string) => {
    const next = [...drafts]
    next[index] = { ...next[index], [key]: value }
    setDrafts(next)
    setSaved(false)
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <label className="block text-sm font-medium text-gray-700">
          Screening Questions (used by Playwright auto-fill)
        </label>
        {answers.length === 0 && (
          <button
            type="button"
            onClick={loadDefaults}
            className="px-3 py-1.5 text-sm rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
          >
            Load Defaults
          </button>
        )}
      </div>

      <div className="space-y-2 mb-3">
        {drafts.map((draft, i) => (
          <div key={i} className="flex gap-2 items-center">
            <input
              className="border border-gray-300 rounded-md px-2 py-1 text-sm flex-1"
              placeholder="Question text"
              value={draft.question}
              onChange={(e) => updateDraft(i, 'question', e.target.value)}
            />
            <input
              className="border border-gray-300 rounded-md px-2 py-1 text-sm w-40"
              placeholder="Answer"
              value={draft.answer}
              onChange={(e) => updateDraft(i, 'answer', e.target.value)}
            />
            <button
              type="button"
              onClick={() => removeDraft(i)}
              className="text-danger hover:bg-danger/10 rounded px-1.5 py-1 text-base leading-none"
              title="Delete question"
            >
              🗑️
            </button>
          </div>
        ))}
        {drafts.length === 0 && (
          <p className="text-sm text-gray-400">
            No questions yet. Load defaults or add your own.
          </p>
        )}
      </div>

      <div className="flex gap-2 items-center">
        <button
          type="button"
          onClick={addNew}
          className="px-3 py-1.5 text-sm rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
        >
          + Add New Question
        </button>
        <button
          type="button"
          onClick={saveAll}
          disabled={saving}
          className="px-3 py-1.5 text-sm rounded-md bg-navy text-white hover:bg-navy/90 disabled:opacity-50"
        >
          {saving ? 'Saving...' : 'Save All'}
        </button>
        {saved && <span className="text-success text-sm">Saved!</span>}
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

function TitleExpansionPanel({ onTitlesSelected }: { onTitlesSelected: (titles: string[]) => void }) {
  const [streaming, setStreaming] = useState(false)
  const [output, setOutput] = useState('')
  const [titles, setTitles] = useState<string[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [showPanel, setShowPanel] = useState(false)
  const [selected, setSelected] = useState<Set<string>>(new Set())

  useEffect(() => {
    if (!titles) return
    const saved = localStorage.getItem('jobflow:title_selection')
    let initial: string[]
    if (saved) {
      try {
        const parsed = JSON.parse(saved) as string[]
        initial = parsed.filter((t) => titles.includes(t))
        if (initial.length === 0) initial = [...titles]
      } catch {
        initial = [...titles]
      }
    } else {
      initial = [...titles]
    }
    setSelected(new Set(initial))
    setShowPanel(true)
  }, [titles])

  const run = () => {
    setStreaming(true)
    setOutput('')
    setTitles(null)
    setError(null)
    setShowPanel(false)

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

  const toggleTitle = (t: string) => {
    const next = new Set(selected)
    if (next.has(t)) next.delete(t)
    else next.add(t)
    setSelected(next)
  }

  const handleUseSelected = () => {
    const sel = Array.from(selected)
    localStorage.setItem('jobflow:title_selection', JSON.stringify(sel))
    onTitlesSelected(sel)
    setShowPanel(false)
  }

  return (
    <div className="bg-card rounded-lg shadow p-5">
      <div className="flex items-center justify-between mb-2">
        <label className="block text-sm font-medium text-gray-700">AI Title Expansion (Claude)</label>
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
        Uses your Target Job Titles to generate a wider list of related titles for searching.
      </p>
      {error && <p className="text-sm text-danger mb-2">{error}</p>}
      {output && !showPanel && (
        <pre className="text-xs bg-gray-50 border border-gray-200 rounded-md p-3 max-h-48 overflow-auto whitespace-pre-wrap">
          {output}
        </pre>
      )}
      {titles && !showPanel && (
        <button
          type="button"
          onClick={() => setShowPanel(true)}
          className="text-xs text-accent hover:underline mt-1"
        >
          Show {titles.length} expanded titles ▾
        </button>
      )}

      {showPanel && titles && (
        <div className="mt-3 border border-gray-200 rounded-lg p-4 bg-gray-50">
          <div className="flex items-center justify-between mb-3">
            <span className="text-sm font-medium text-gray-700">
              Searching with{' '}
              <span className="text-accent font-semibold">{selected.size}</span> of{' '}
              {titles.length} suggested titles
            </span>
            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setSelected(new Set(titles))}
                className="text-xs text-accent hover:underline"
              >
                Select All
              </button>
              <button
                type="button"
                onClick={() => setSelected(new Set())}
                className="text-xs text-gray-500 hover:underline"
              >
                Deselect All
              </button>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-1 max-h-56 overflow-y-auto mb-3 pr-1">
            {titles.map((t) => (
              <label
                key={t}
                className="flex items-center gap-2 text-sm text-gray-700 hover:bg-white rounded px-2 py-1"
              >
                <input
                  type="checkbox"
                  checked={selected.has(t)}
                  onChange={() => toggleTitle(t)}
                  className="shrink-0"
                />
                <span className="truncate">{t}</span>
              </label>
            ))}
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={handleUseSelected}
              className="px-3 py-1.5 text-sm rounded-md bg-accent text-white hover:bg-accent/90"
            >
              Search With Selected Titles ({selected.size})
            </button>
            <button
              type="button"
              onClick={() => setShowPanel(false)}
              className="px-3 py-1.5 text-sm rounded-md border border-gray-300 text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
          </div>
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
      <h1 className="text-2xl font-semibold text-navy mb-4 flex items-center gap-2">
        <JFBadge size={26} />
        Settings
      </h1>
      <form onSubmit={save} className="space-y-6">
        <div className="bg-card rounded-lg shadow p-5 grid grid-cols-2 gap-4">
          {field('name', 'Full Name')}
          {field('email', 'Email', 'email')}
          {field('phone', 'Phone')}
          {field('linkedin_url', 'LinkedIn URL')}

          {/* Location Preference Dropdown */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Location Preference</label>
            <select
              className="border border-gray-300 rounded-md px-3 py-1.5 text-sm w-full"
              value={LOCATION_OPTIONS.includes(form.location) ? form.location : LOCATION_OPTIONS[0]}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
            >
              {LOCATION_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>

          {/* Work Authorization Dropdown */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Work Authorization</label>
            <select
              className="border border-gray-300 rounded-md px-3 py-1.5 text-sm w-full"
              value={form.work_auth || ''}
              onChange={(e) => setForm({ ...form, work_auth: e.target.value })}
            >
              <option value="">— Select —</option>
              {WORK_AUTH_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>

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
          <ScreeningQuestionsManager
            answers={form.screening_answers}
            onReload={reload}
            salaryMin={form.salary_min}
          />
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

        <TitleExpansionPanel
          onTitlesSelected={(titles) => {
            setForm({ ...form, target_titles: titles })
            setSaved(false)
          }}
        />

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

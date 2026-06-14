import type { JobFilters } from '../hooks/useJobs'

interface Props {
  filters: JobFilters
  onChange: (filters: JobFilters) => void
  sourceBoards: string[]
}

export default function FilterBar({ filters, onChange, sourceBoards }: Props) {
  const set = (patch: Partial<JobFilters>) => onChange({ ...filters, ...patch })

  return (
    <div className="bg-card rounded-lg shadow p-3 flex flex-wrap gap-3 items-end">
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Location</label>
        <select
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm"
          value={filters.location_type || 'Remote Only'}
          onChange={(e) => set({ location_type: e.target.value })}
        >
          <option value="Remote Only">🌐 Remote Only</option>
          <option value="Hybrid">🏢 Hybrid</option>
          <option value="Onsite">🏙️ Onsite</option>
          <option value="Remote + Hybrid">🌐🏢 Remote + Hybrid</option>
          <option value="All Locations">🌐🏢🏙️ All Locations</option>
        </select>
      </div>

      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Source Board</label>
        <select
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm"
          value={filters.source_board || ''}
          onChange={(e) => set({ source_board: e.target.value || undefined })}
        >
          <option value="">All Boards</option>
          {sourceBoards.map((b) => (
            <option key={b} value={b}>
              {b}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Date Posted</label>
        <select
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm"
          value={filters.date_posted || ''}
          onChange={(e) => set({ date_posted: e.target.value || undefined })}
        >
          <option value="">Any time</option>
          <option value="today">Today</option>
          <option value="week">This Week</option>
          <option value="month">This Month</option>
        </select>
      </div>

      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Min Salary</label>
        <input
          type="number"
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm w-28"
          placeholder="$0"
          value={filters.min_salary ?? ''}
          onChange={(e) => set({ min_salary: e.target.value ? Number(e.target.value) : undefined })}
        />
      </div>

      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Max Salary</label>
        <input
          type="number"
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm w-28"
          placeholder="No max"
          value={filters.max_salary ?? ''}
          onChange={(e) => set({ max_salary: e.target.value ? Number(e.target.value) : undefined })}
        />
      </div>

      <div>
        <label className="block text-xs font-medium text-gray-500 mb-1">Sort by</label>
        <select
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm"
          value={filters.sort || 'recent'}
          onChange={(e) => set({ sort: e.target.value })}
        >
          <option value="recent">Most Recent</option>
          <option value="relevance">Relevance</option>
          <option value="company">Company Name</option>
        </select>
      </div>

      <div className="flex-1 min-w-48">
        <label className="block text-xs font-medium text-gray-500 mb-1">Search</label>
        <input
          type="text"
          className="border border-gray-300 rounded-md px-2 py-1.5 text-sm w-full"
          placeholder="Search title, company, description..."
          value={filters.search || ''}
          onChange={(e) => set({ search: e.target.value || undefined })}
        />
      </div>
    </div>
  )
}

import { useNavigate } from 'react-router-dom'
import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'
import JFBadge from '../components/JFBadge'
import { useDashboard } from '../hooks/useDashboard'

const STATUS_COLORS: Record<string, string> = {
  Applied: '#9CA3AF',
  'Phone Screen': '#2D7DD2',
  Interview: '#F59E0B',
  Offer: '#22C55E',
  Rejected: '#EF4444',
  Withdrew: '#6B7280',
}

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="bg-card rounded-lg shadow p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className="text-2xl font-semibold text-navy mt-1">{value}</p>
    </div>
  )
}

export default function Dashboard() {
  const { stats, loading, error } = useDashboard()
  const navigate = useNavigate()

  const statusData = stats
    ? Object.entries(stats.status_breakdown).map(([name, value]) => ({ name, value }))
    : []

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-navy flex items-center gap-2">
          <JFBadge size={26} />
          Dashboard
        </h1>
        <button
          type="button"
          onClick={() => navigate('/search')}
          className="px-4 py-2 text-sm font-medium rounded-md bg-accent text-white hover:bg-accent/90"
        >
          Start New Search
        </button>
      </div>

      {error && <p className="text-danger text-sm">{error}</p>}
      {loading && <p className="text-gray-500 text-sm">Loading dashboard...</p>}

      {stats && (
        <>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            <StatCard label="Jobs found in last scrape" value={stats.jobs_last_scrape} />
            <StatCard label="New jobs since last visit" value={stats.new_jobs_since_last_visit} />
            <StatCard label="Applications this week" value={stats.applications_this_week} />
            <StatCard label="Applications this month" value={stats.applications_this_month} />
            <StatCard label="Applications all-time" value={stats.applications_all_time} />
            <StatCard label="Application streak" value={`${stats.application_streak_days} days`} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="bg-card rounded-lg shadow p-4">
              <h2 className="font-semibold text-navy mb-2">Application status breakdown</h2>
              {statusData.length === 0 ? (
                <p className="text-sm text-gray-500">No applications yet.</p>
              ) : (
                <div style={{ width: '100%', height: 260 }}>
                  <ResponsiveContainer>
                    <PieChart>
                      <Pie data={statusData} dataKey="value" nameKey="name" innerRadius={60} outerRadius={90} paddingAngle={2}>
                        {statusData.map((entry) => (
                          <Cell key={entry.name} fill={STATUS_COLORS[entry.name] ?? '#94A3B8'} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="bg-card rounded-lg shadow p-4">
              <h2 className="font-semibold text-navy mb-2">Top companies applied to</h2>
              {stats.top_companies.length === 0 ? (
                <p className="text-sm text-gray-500">No applications yet.</p>
              ) : (
                <ul className="space-y-2">
                  {stats.top_companies.map((c) => (
                    <li key={c.company} className="flex items-center justify-between text-sm">
                      <span className="text-gray-700">{c.company}</span>
                      <span className="font-medium text-navy">{c.count}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}

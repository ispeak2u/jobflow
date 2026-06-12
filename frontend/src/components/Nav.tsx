import { NavLink } from 'react-router-dom'

const tabs = [
  { to: '/', label: 'Dashboard' },
  { to: '/search', label: 'Job Search' },
  { to: '/saved', label: 'Saved Jobs' },
  { to: '/applications', label: 'Applications' },
  { to: '/settings', label: 'Settings' },
]

export default function Nav() {
  return (
    <header className="bg-navy text-white">
      <div className="mx-auto max-w-7xl px-4 flex items-center justify-between h-16">
        <div className="flex items-center gap-2">
          <span className="text-xl font-semibold tracking-tight">TalentFlow</span>
        </div>
        <nav className="flex gap-1">
          {tabs.map((tab) => (
            <NavLink
              key={tab.to}
              to={tab.to}
              className={({ isActive }) =>
                `px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  isActive ? 'bg-accent text-white' : 'text-gray-200 hover:bg-white/10'
                }`
              }
            >
              {tab.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  )
}

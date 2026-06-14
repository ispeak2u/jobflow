import { Link, NavLink } from 'react-router-dom'

const tabs = [
  { to: '/', label: 'Dashboard' },
  { to: '/search', label: 'Job Search' },
  { to: '/saved', label: 'Saved Jobs' },
  { to: '/applications', label: 'Applications' },
  { to: '/settings', label: 'Settings' },
]

function JFLogoMark() {
  return (
    <svg width="34" height="34" viewBox="0 0 34 34" xmlns="http://www.w3.org/2000/svg" aria-label="JobFlow">
      <rect width="34" height="34" rx="8" fill="#2d7dd2" />
      <text
        x="17"
        y="24"
        textAnchor="middle"
        fontFamily="system-ui,Arial,sans-serif"
        fontWeight="700"
        fontSize="16"
        fill="#ffffff"
      >
        JF
      </text>
    </svg>
  )
}

export default function Nav() {
  return (
    <header className="bg-navy text-white">
      <div className="mx-auto max-w-7xl px-4 flex items-center justify-between h-16">
        {/* Logo — collapses "JobFlow" text on small screens */}
        <Link to="/" className="flex items-center gap-2.5 shrink-0 hover:opacity-90 transition-opacity">
          <JFLogoMark />
          <span className="hidden sm:block text-xl font-semibold tracking-tight">JobFlow</span>
        </Link>

        <nav className="flex gap-1">
          {tabs.map((tab) => (
            <NavLink
              key={tab.to}
              to={tab.to}
              end={tab.to === '/'}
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

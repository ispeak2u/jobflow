import { Routes, Route } from 'react-router-dom'
import Nav from './components/Nav'
import Dashboard from './pages/Dashboard'
import JobSearch from './pages/JobSearch'
import SavedJobs from './pages/SavedJobs'
import Applications from './pages/Applications'
import Settings from './pages/Settings'

export default function App() {
  return (
    <div className="min-h-screen bg-app-bg">
      <Nav />
      <main className="mx-auto max-w-7xl px-4 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/search" element={<JobSearch />} />
          <Route path="/saved" element={<SavedJobs />} />
          <Route path="/applications" element={<Applications />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </main>
    </div>
  )
}

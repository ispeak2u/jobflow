import { useState } from 'react'
import { Route, Routes } from 'react-router-dom'
import Nav from './components/Nav'
import SplashScreen from './components/SplashScreen'
import Applications from './pages/Applications'
import Dashboard from './pages/Dashboard'
import JobSearch from './pages/JobSearch'
import SavedJobs from './pages/SavedJobs'
import Settings from './pages/Settings'

function useSplash(): [boolean, () => void] {
  const [show, setShow] = useState(() => {
    if (sessionStorage.getItem('jobflow:splash_shown')) return false
    sessionStorage.setItem('jobflow:splash_shown', '1')
    return true
  })
  return [show, () => setShow(false)]
}

export default function App() {
  const [showSplash, dismissSplash] = useSplash()

  return (
    <div className="min-h-screen bg-app-bg">
      {showSplash && <SplashScreen onDone={dismissSplash} />}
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

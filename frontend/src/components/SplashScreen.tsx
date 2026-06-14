import { useEffect, useState } from 'react'

interface Props {
  onDone: () => void
}

export default function SplashScreen({ onDone }: Props) {
  const [fading, setFading] = useState(false)

  useEffect(() => {
    const show = setTimeout(() => setFading(true), 1500)
    const hide = setTimeout(onDone, 1500 + 500)
    return () => {
      clearTimeout(show)
      clearTimeout(hide)
    }
  }, [onDone])

  return (
    <div
      className={`fixed inset-0 z-50 flex flex-col items-center justify-center transition-opacity duration-500 ${
        fading ? 'opacity-0 pointer-events-none' : 'opacity-100'
      }`}
      style={{ background: '#0f2342' }}
    >
      <div className="flex flex-col items-center gap-5 splash-fade-in">
        {/* Large JF mark */}
        <svg
          width="88"
          height="88"
          viewBox="0 0 88 88"
          xmlns="http://www.w3.org/2000/svg"
        >
          <rect width="88" height="88" rx="18" fill="#2d7dd2" />
          <text
            x="44"
            y="62"
            textAnchor="middle"
            fontFamily="system-ui,Arial,sans-serif"
            fontWeight="700"
            fontSize="42"
            fill="#ffffff"
          >
            JF
          </text>
        </svg>

        <span
          style={{
            color: '#ffffff',
            fontSize: '2rem',
            fontWeight: 700,
            letterSpacing: '0.04em',
            fontFamily: 'system-ui,sans-serif',
          }}
        >
          JobFlow
        </span>

        <span style={{ color: 'rgba(255,255,255,0.45)', fontSize: '0.875rem', fontFamily: 'system-ui,sans-serif' }}>
          AI-powered job search
        </span>
      </div>
    </div>
  )
}

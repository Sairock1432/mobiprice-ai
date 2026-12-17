import { lazy, Suspense, useEffect, useState } from 'react'
import { Menu, Moon, Smartphone, Sun, X } from 'lucide-react'

const HomePage = lazy(() => import('./pages/HomePage'))
const PredictPage = lazy(() => import('./pages/PredictPage'))
const AnalyticsPage = lazy(() => import('./pages/AnalyticsPage'))
const ComparePage = lazy(() => import('./pages/ComparePage'))
const InsightsPage = lazy(() => import('./pages/InsightsPage'))
const HistoryPage = lazy(() => import('./pages/HistoryPage'))
const AboutPage = lazy(() => import('./pages/AboutPage'))

function LoadingSkeleton() {
  return (
    <div className="page-container page-skeleton" aria-label="Loading page">
      <div className="skeleton-line wide" />
      <div className="skeleton-grid">
        <div className="skeleton-card" />
        <div className="skeleton-card" />
      </div>
    </div>
  )
}

export default function App() {
  const [page, setPage] = useState('home')
  const [theme, setTheme] = useState<'dark' | 'light'>(
    (localStorage.getItem('mobiprice-theme') as 'dark' | 'light') || 'dark'
  )
  const [menu, setMenu] = useState(false)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('mobiprice-theme', theme)
  }, [theme])

  const navigate = (next: string) => {
    setPage(next)
    setMenu(false)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const links = [
    ['home', 'Home'], ['predict', 'Predict'], ['analytics', 'Analytics'],
    ['compare', 'Compare'], ['insights', 'Model Insights'], ['history', 'History'], ['about', 'About'],
  ] as const

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" onClick={() => navigate('home')} aria-label="MobiPrice AI home">
          <span className="brand-mark"><Smartphone size={18} /></span>
          <span>MobiPrice <b>AI</b></span>
        </button>
        <nav className={menu ? 'nav open' : 'nav'} aria-label="Primary navigation">
          {links.map(([id, label]) => (
            <button key={id} className={page === id ? 'active' : ''} onClick={() => navigate(id)}>{label}</button>
          ))}
        </nav>
        <div className="top-actions">
          <button className="icon-button" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} aria-label="Toggle theme">
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          <button className="menu-button" onClick={() => setMenu(!menu)} aria-label="Open menu">
            {menu ? <X /> : <Menu />}
          </button>
        </div>
      </header>
      <main>
        <Suspense fallback={<LoadingSkeleton />}>
          {page === 'home' && <HomePage navigate={navigate} />}
          {page === 'predict' && <PredictPage />}
          {page === 'analytics' && <AnalyticsPage />}
          {page === 'compare' && <ComparePage />}
          {page === 'insights' && <InsightsPage />}
          {page === 'history' && <HistoryPage />}
          {page === 'about' && <AboutPage />}
        </Suspense>
      </main>
      <footer>
        <div className="brand"><span className="brand-mark"><Smartphone size={16} /></span><span>MobiPrice <b>AI</b></span></div>
        <p>Evidence-based smartphone price intelligence.</p>
      </footer>
    </div>
  )
}

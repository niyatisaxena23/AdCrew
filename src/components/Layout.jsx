import { useEffect, useState } from 'react'
import { NavLink, Outlet, Link } from 'react-router-dom'
import { AlertTriangle, CheckCircle2, XCircle } from 'lucide-react'
import Logo from './Logo'
import { api } from '../services/api'

const links = [['/dashboard', 'Dashboard'], ['/create', 'New campaign'], ['/history', 'History']]

export function Toaster() {
  const [items, setItems] = useState([])
  useEffect(() => {
    const on = (e) => {
      const t = { id: Math.random(), ...e.detail }
      setItems((x) => [...x, t])
      setTimeout(() => setItems((x) => x.filter((i) => i.id !== t.id)), 3500)
    }
    window.addEventListener('toast', on)
    return () => window.removeEventListener('toast', on)
  }, [])
  return (
    <div className="fixed bottom-5 right-5 z-50 flex flex-col gap-2" role="status" aria-live="polite">
      {items.map((t) => (
        <div key={t.id} className="flex items-center gap-2 rounded-xl bg-ink px-4 py-3 text-sm text-white shadow-lift">
          {t.kind === 'error' ? <XCircle size={16} className="text-red-300" /> : <CheckCircle2 size={16} className="text-emerald-300" />}
          {t.message}
        </div>
      ))}
    </div>
  )
}

export function ModeBanner({ config }) {
  if (!config || config.mode === 'live') return null
  return (
    <div className="border-b border-amber-200 bg-amber-50 px-4 py-2 text-center text-sm text-amber-900">
      <AlertTriangle size={14} className="mr-1.5 inline -mt-0.5" />
      <b>Demo mode</b> — no LLM API key is configured, so output is template-based, not AI-generated. Add a key in <code>backend/.env</code> for real agent calls.
    </div>
  )
}

export default function Layout() {
  const [config, setConfig] = useState(null)
  useEffect(() => { api.config().then(setConfig).catch(() => {}) }, [])
  return (
    <div className="min-h-screen bg-violet-50/40">
      <ModeBanner config={config} />
      <header className="sticky top-0 z-30 border-b border-line bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
          <Logo to="/dashboard" />
          <nav className="flex items-center gap-1 text-sm font-semibold">
            {links.map(([to, label]) => (
              <NavLink key={to} to={to} className={({ isActive }) => `rounded-lg px-3 py-2 ${isActive ? 'bg-violet-100 text-violet-700' : 'text-ink-soft hover:text-ink'}`}>{label}</NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8"><Outlet context={{ config }} /></main>
      <Toaster />
    </div>
  )
}

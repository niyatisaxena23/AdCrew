import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Search, Trash2 } from 'lucide-react'
import { api } from '../services/api'
import { fmtDate, toast } from '../utils'

export default function History() {
  const [items, setItems] = useState(null)
  const [q, setQ] = useState('')
  const load = (s = q) => api.campaigns(s).then((r) => setItems(r.campaigns)).catch((e) => toast(e.message, 'error'))
  useEffect(() => { const t = setTimeout(() => load(q), 250); return () => clearTimeout(t) }, [q])
  const remove = async (c) => {
    if (!window.confirm(`Delete “${c.name}”? This cannot be undone.`)) return
    try { await api.deleteCampaign(c.id); toast('Campaign deleted'); load() } catch (e) { toast(e.message, 'error') }
  }
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-3xl font-bold">Campaign history</h1>
        <div className="relative w-full sm:w-72">
          <Search size={16} className="absolute left-3 top-3 text-ink-faint" />
          <input className="input pl-9" placeholder="Search by product name" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search campaigns" />
        </div>
      </div>
      {items === null ? <p className="text-ink-soft">Loading…</p> : items.length === 0 ? (
        <div className="card text-center text-ink-soft">{q ? 'No campaigns match that search.' : 'No saved campaigns yet.'} <Link className="font-semibold text-violet-700" to="/create">Create one</Link></div>
      ) : (
        <ul className="grid gap-4 md:grid-cols-2">
          {items.map((c) => (
            <li key={c.id} className="card flex items-start justify-between gap-3">
              <Link to={`/campaign/${c.id}`} className="min-w-0 flex-1">
                <div className="truncate font-display text-lg font-bold">{c.name}</div>
                <div className="mt-1 text-sm text-ink-soft">{c.content_type} · {c.objective}</div>
                <div className="mt-2 flex flex-wrap gap-1.5">{c.platforms.map((p) => <span key={p} className="rounded-full bg-violet-100 px-2 py-0.5 text-xs font-medium text-violet-700">{p}</span>)}</div>
                <div className="mt-2 text-xs text-ink-faint">{fmtDate(c.created_at)}{c.mode === 'demo' ? ' · demo mode' : ''}</div>
              </Link>
              <button onClick={() => remove(c)} aria-label={`Delete ${c.name}`} className="rounded-lg p-2 text-ink-faint hover:bg-red-50 hover:text-red-600"><Trash2 size={16} /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

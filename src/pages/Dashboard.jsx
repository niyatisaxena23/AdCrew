import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Activity, FolderOpen, Plus } from 'lucide-react'
import AgentCard from '../components/AgentCard'
import { api } from '../services/api'
import { fmtDate } from '../utils'

export default function Dashboard() {
  const [dash, setDash] = useState(null)
  const [agents, setAgents] = useState([])
  const [error, setError] = useState('')
  useEffect(() => {
    Promise.all([api.dashboard(), api.agentsStatus()]).then(([d, a]) => { setDash(d); setAgents(a.agents) }).catch((e) => setError(e.message))
  }, [])
  if (error) return <p className="card text-red-600">{error}</p>
  if (!dash) return <p className="text-ink-soft">Loading…</p>
  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="mt-1 text-ink-soft">{dash.total_campaigns} campaign{dash.total_campaigns === 1 ? '' : 's'} generated so far.</p>
        </div>
        <Link to="/create" className="btn-primary btn"><Plus size={16} /> New campaign</Link>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <section className="card">
          <div className="mb-4 flex items-center justify-between"><h2 className="text-lg font-bold">Recent campaigns</h2><Link to="/history" className="text-sm font-semibold text-violet-700">View all</Link></div>
          {dash.recent.length === 0 ? (
            <div className="rounded-xl bg-violet-50 p-8 text-center"><FolderOpen className="mx-auto text-violet-500" /><p className="mt-2 text-ink-soft">No campaigns yet. Create your first one to see it here.</p></div>
          ) : (
            <ul className="divide-y divide-line">
              {dash.recent.map((c) => (
                <li key={c.id}>
                  <Link to={`/campaign/${c.id}`} className="flex items-center justify-between gap-3 py-3 hover:text-violet-700">
                    <div><div className="font-semibold">{c.name}</div><div className="text-sm text-ink-soft">{c.objective} · {c.platforms.join(', ')}</div></div>
                    <div className="shrink-0 text-right text-xs text-ink-faint">{fmtDate(c.created_at)}{c.mode === 'demo' && <div className="text-amber-600">demo</div>}</div>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-bold"><Activity size={18} /> Recent activity</h2>
          {dash.activity.length === 0 ? <p className="text-sm text-ink-soft">Activity appears here as you create, edit and regenerate campaigns.</p> : (
            <ul className="space-y-3">{dash.activity.map((a, i) => (
              <li key={i} className="text-sm"><div>{a.message}</div><div className="text-xs text-ink-faint">{new Date(a.created_at).toLocaleString()}</div></li>
            ))}</ul>
          )}
        </section>
      </div>

      <section>
        <h2 className="mb-4 text-lg font-bold">Your seven agents</h2>
        <div className="grid gap-4 md:grid-cols-2">
          {agents.map((a, i) => (
            <AgentCard key={a.key} index={i} agent={{ ...a, status: undefined, progress: undefined,
              summary: a.stats.runs ? `${a.stats.completed} run${a.stats.completed === 1 ? '' : 's'} completed${a.stats.failed ? `, ${a.stats.failed} failed` : ''}${a.stats.avg_duration_ms ? ` · avg ${(a.stats.avg_duration_ms / 1000).toFixed(1)}s` : ''}` : 'No runs yet' }} />
          ))}
        </div>
      </section>
    </div>
  )
}

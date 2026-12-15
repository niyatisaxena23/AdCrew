import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowRight, RotateCcw } from 'lucide-react'
import AgentCard from '../components/AgentCard'
import { api } from '../services/api'

export default function Execution() {
  const { runId } = useParams()
  const nav = useNavigate()
  const [run, setRun] = useState(null)
  const [error, setError] = useState('')
  const timer = useRef(null)

  useEffect(() => {
    let stopped = false, misses = 0
    const poll = async () => {
      try {
        const r = await api.runStatus(runId)
        if (stopped) return
        setRun(r); misses = 0
        if (r.status === 'completed') { timer.current = setTimeout(() => nav(`/campaign/${r.campaign_id}`, { replace: true }), 1400); return }
        if (r.status === 'failed') return
      } catch (e) {
        if (++misses > 5) { setError(e.message); return }
      }
      timer.current = setTimeout(poll, 700)
    }
    poll()
    return () => { stopped = true; clearTimeout(timer.current) }
  }, [runId, nav])

  if (error) return <div className="card text-red-600">{error} <Link to="/create" className="font-semibold underline">Back to the form</Link></div>
  if (!run) return <p className="text-ink-soft">Connecting to the orchestrator…</p>

  const done = run.agents.filter((a) => ['completed', 'skipped'].includes(a.status)).length
  const failedAgent = run.agents.find((a) => a.status === 'failed' && run.status === 'failed')
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{run.status === 'completed' ? 'Campaign ready' : run.status === 'failed' ? 'Generation stopped' : 'Your agents are working'}</h1>
        <p className="mt-1 text-ink-soft">{done} of {run.agents.length} agents finished. Each agent receives what the earlier ones produced.</p>
        <div className="mt-3 h-2 overflow-hidden rounded-full bg-violet-100"><div className="h-full rounded-full transition-all duration-500" style={{ width: `${(done / run.agents.length) * 100}%`, backgroundImage: 'linear-gradient(90deg,#6D4AFF,#2F6BFF)' }} /></div>
      </div>

      {run.status === 'failed' && (
        <div className="card border-red-200 bg-red-50">
          <h2 className="font-bold text-red-700">{failedAgent ? `${failedAgent.name} failed` : 'The workflow failed'}</h2>
          <p className="mt-1 text-sm text-red-700">{run.error}</p>
          <p className="mt-2 text-sm text-ink-soft">Check your API key and model in <code>backend/.env</code>, then try again. Your answers are not saved, so you will need to fill the form again.</p>
          <Link to="/create" className="btn-ghost btn mt-3"><RotateCcw size={15} /> Back to the form</Link>
        </div>
      )}

      <div className="space-y-3">{run.agents.map((a, i) => <AgentCard key={a.key} agent={a} index={i} />)}</div>

      {run.status === 'completed' && <Link to={`/campaign/${run.campaign_id}`} className="btn-primary btn">View campaign <ArrowRight size={16} /></Link>}
    </div>
  )
}

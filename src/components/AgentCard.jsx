import { CheckCircle2, Clock, Loader2, MinusCircle, XCircle } from 'lucide-react'
import { AGENT_ICONS } from '../constants'

const STATUS = {
  waiting: { label: 'Waiting', cls: 'bg-slate-100 text-slate-600', Icon: Clock },
  processing: { label: 'Processing', cls: 'bg-violet-100 text-violet-700', Icon: Loader2 },
  completed: { label: 'Completed', cls: 'bg-emerald-100 text-emerald-700', Icon: CheckCircle2 },
  failed: { label: 'Failed', cls: 'bg-red-100 text-red-700', Icon: XCircle },
  skipped: { label: 'Skipped', cls: 'bg-slate-100 text-slate-500', Icon: MinusCircle },
}

export default function AgentCard({ agent, index }) {
  const s = STATUS[agent.status] || STATUS.waiting
  const Icon = AGENT_ICONS[agent.icon] || Clock
  const active = agent.status === 'processing'
  return (
    <article className={`card transition ${active ? 'border-violet-500 ring-4 ring-violet-100' : ''} ${agent.status === 'waiting' ? 'opacity-70' : ''}`}>
      <div className="flex items-start gap-4">
        <span className={`grid h-11 w-11 shrink-0 place-items-center rounded-xl ${agent.status === 'completed' ? 'bg-violet-600 text-white' : 'bg-violet-100 text-violet-700'}`}>
          <Icon size={20} />
        </span>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-base font-bold">{index != null && <span className="mr-2 text-ink-faint">{index + 1}.</span>}{agent.name}</h3>
            <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${s.cls}`}>
              <s.Icon size={13} className={active ? 'animate-spin' : ''} />{s.label}
            </span>
          </div>
          <p className="mt-1 text-sm text-ink-soft">{agent.description}</p>
          {agent.status !== undefined && agent.progress !== undefined && (
            <div className="relative mt-3 h-1.5 overflow-hidden rounded-full bg-violet-100" role="progressbar" aria-valuenow={agent.progress}>
              <div className={`h-full rounded-full transition-all duration-500 ${agent.status === 'failed' ? 'bg-red-500' : 'bg-violet-600'}`}
                   style={{ width: active ? '0%' : `${agent.status === 'waiting' ? 0 : agent.progress}%` }} />
              {active && <div className="bar-indeterminate absolute inset-0" />}
            </div>
          )}
          {agent.summary && <p className="mt-3 rounded-lg bg-violet-50 px-3 py-2 text-sm text-ink">{agent.summary}</p>}
          {agent.error && <p className="mt-2 text-xs text-red-600">{agent.error}</p>}
          {agent.attempts > 1 && <p className="mt-1 text-xs text-ink-faint">Attempt {agent.attempts}{agent.duration_ms ? ` · ${(agent.duration_ms / 1000).toFixed(1)}s` : ''}</p>}
          {agent.attempts <= 1 && agent.duration_ms != null && <p className="mt-1 text-xs text-ink-faint">{(agent.duration_ms / 1000).toFixed(1)}s</p>}
        </div>
      </div>
    </article>
  )
}

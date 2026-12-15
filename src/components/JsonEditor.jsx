import { useLayoutEffect, useRef } from 'react'
import { Plus, X } from 'lucide-react'
import { humanize } from '../utils'

const HEX = /^#[0-9a-f]{6}$/i

function AutoText({ value, onChange, label }) {
  const ref = useRef(null)
  useLayoutEffect(() => {
    const el = ref.current
    if (el) { el.style.height = 'auto'; el.style.height = `${el.scrollHeight + 2}px` }
  }, [value])
  return (
    <div className="flex items-start gap-2">
      {HEX.test(value) && <span className="mt-2 h-6 w-6 shrink-0 rounded-md border border-line" style={{ background: value }} />}
      <textarea ref={ref} rows={1} value={value} aria-label={label} onChange={(e) => onChange(e.target.value)}
                className="input resize-none leading-relaxed" />
    </div>
  )
}

/** Recursively editable view of any JSON value: strings → text areas, arrays → lists, objects → labelled groups. */
export default function JsonEditor({ value, onChange, label = 'value' }) {
  if (value == null || typeof value === 'number' || typeof value === 'boolean') {
    return <span className="text-sm text-ink-soft">{value == null ? '—' : String(value)}</span>
  }
  if (typeof value === 'string') return <AutoText value={value} onChange={onChange} label={label} />

  if (Array.isArray(value)) {
    const simple = value.every((x) => typeof x === 'string')
    return (
      <div className="space-y-2">
        {value.map((item, i) => (
          <div key={i} className={`flex items-start gap-2 ${simple ? '' : 'rounded-xl border border-line bg-violet-50/50 p-3'}`}>
            <div className="min-w-0 flex-1">
              <JsonEditor value={item} label={`${label} ${i + 1}`} onChange={(v) => onChange(value.map((x, j) => (j === i ? v : x)))} />
            </div>
            <button type="button" aria-label={`Remove item ${i + 1}`} onClick={() => onChange(value.filter((_, j) => j !== i))}
                    className="mt-2 rounded-md p-1 text-ink-faint hover:bg-red-50 hover:text-red-600"><X size={14} /></button>
          </div>
        ))}
        {simple && (
          <button type="button" onClick={() => onChange([...value, ''])} className="btn-ghost btn btn-sm"><Plus size={13} /> Add</button>
        )}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {Object.entries(value).map(([k, v]) => {
        if (v === '' && typeof v === 'string' && !['post', 'cta'].includes(k)) return null
        if (Array.isArray(v) && !v.length) return null
        return (
          <div key={k}>
            <div className="mb-1.5 text-sm font-semibold text-ink-soft">{humanize(k)}</div>
            <JsonEditor value={v} label={humanize(k)} onChange={(nv) => onChange({ ...value, [k]: nv })} />
          </div>
        )
      })}
    </div>
  )
}

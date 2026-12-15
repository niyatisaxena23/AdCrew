import { useEffect, useState } from 'react'
import { Link, useNavigate, useOutletContext, useParams } from 'react-router-dom'
import { Check, Copy, Download, ImageIcon, Loader2, RefreshCw, Save, ShieldCheck, Trash2 } from 'lucide-react'
import JsonEditor from '../components/JsonEditor'
import { api } from '../services/api'
import { copyText, download, fmtDate, getIn, humanize, setIn, toast, toText } from '../utils'

// Each tab is a list of blocks: a path into the campaign data, plus the agent that regenerates it.
const TABS = [
  { id: 'product', label: 'Product Analysis', blocks: [{ path: ['product_analysis'], agent: 'product_analysis' }] },
  { id: 'audience', label: 'Target Audience Insights', blocks: [{ path: ['audience'], agent: 'audience' }] },
  { id: 'description', label: 'Product Description', blocks: [{ path: ['copy', 'product_description'], agent: 'copy' }] },
  { id: 'headlines', label: 'Advertisement Headlines', blocks: [{ path: ['copy', 'headlines'], agent: 'copy' }] },
  { id: 'slogans', label: 'Slogans and Taglines', blocks: [{ path: ['copy', 'slogans'], agent: 'copy' }] },
  { id: 'captions', label: 'Social Media Captions', blocks: [
    { title: 'Promotional captions', path: ['copy', 'captions'], agent: 'copy' },
    { title: 'Platform versions', path: ['social'], agent: 'social' }] },
  { id: 'hashtags', label: 'Hashtags', blocks: [{ path: ['copy', 'hashtags'], agent: 'copy' }] },
  { id: 'ctas', label: 'Call-to-Action Suggestions', blocks: [{ path: ['copy', 'ctas'], agent: 'copy' }] },
  { id: 'creative', label: 'Creative Visual Concepts', preview: true, blocks: [
    { title: 'Concepts', path: ['creative', 'concepts'], agent: 'creative' },
    { title: 'Colour palette', path: ['creative', 'palette'], agent: 'creative', noRegen: true },
    { title: 'Visual style', path: ['creative', 'visual_style'], agent: 'creative', noRegen: true },
    { title: 'Poster and banner concepts', path: ['creative', 'poster_banner_concepts'], agent: 'creative', noRegen: true }] },
  { id: 'prompts', label: 'Image Generation Prompts', images: true, blocks: [{ path: ['creative', 'image_prompts'], agent: 'creative' }] },
  { id: 'video', label: 'Video Advertisement Scripts', blocks: [{ path: ['video'], agent: 'video' }] },
]

function ConceptPreview({ creative, copy, name }) {
  const [a = '#6D4AFF', b = '#2F6BFF', , ink = '#1B1640'] = creative.palette || []
  return (
    <div className="mb-6 overflow-hidden rounded-2xl border border-line" aria-label="Visual concept preview">
      <div className="grid min-h-[220px] items-center gap-4 p-8 sm:grid-cols-[1.2fr_.8fr]" style={{ backgroundImage: `linear-gradient(135deg, ${a}, ${b})` }}>
        <div className="text-white">
          <div className="text-sm opacity-80">{creative.visual_style}</div>
          <div className="mt-2 font-display text-3xl font-extrabold leading-tight drop-shadow">{copy.headlines?.[0] || name}</div>
          <div className="mt-4 inline-block rounded-full bg-white px-4 py-2 text-sm font-bold" style={{ color: ink }}>{copy.ctas?.[0] || 'Learn more'}</div>
        </div>
        <div className="grid h-36 place-items-center rounded-2xl border-2 border-dashed border-white/60 text-center text-sm text-white/90">Product shot<br />goes here</div>
      </div>
      <p className="bg-violet-50 px-4 py-2 text-xs text-ink-soft">Concept preview built from the Creative Director’s palette and your copy. Use the image prompts to produce final artwork.</p>
    </div>
  )
}

function Block({ block, data, onEdit, onRegenerate, busy, children }) {
  const [open, setOpen] = useState(false)
  const [note, setNote] = useState('')
  const [copied, setCopied] = useState(false)
  const value = getIn(data, block.path)
  const doCopy = async () => { await copyText(toText(value)); setCopied(true); toast('Copied to clipboard'); setTimeout(() => setCopied(false), 1500) }
  return (
    <section className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-base font-bold">{block.title || ''}</h3>
        <div className="flex gap-2">
          <button className="btn-ghost btn btn-sm" onClick={doCopy}>{copied ? <Check size={13} /> : <Copy size={13} />} Copy</button>
          {!block.noRegen && <button className="btn-ghost btn btn-sm" disabled={busy} onClick={() => setOpen((o) => !o)}><RefreshCw size={13} className={busy ? 'animate-spin' : ''} /> Regenerate</button>}
        </div>
      </div>
      {open && (
        <div className="rounded-xl border border-violet-200 bg-violet-50 p-3">
          <label className="text-sm font-semibold" htmlFor={`note-${block.path.join('-')}`}>Instructions for the agent (optional)</label>
          <div className="mt-1.5 flex flex-wrap gap-2">
            <input id={`note-${block.path.join('-')}`} className="input flex-1" placeholder="e.g. make it shorter and more playful" value={note} onChange={(e) => setNote(e.target.value)} />
            <button className="btn-primary btn btn-sm" disabled={busy} onClick={() => { setOpen(false); onRegenerate(block.agent, note); setNote('') }}>Regenerate</button>
          </div>
          {block.agent === 'copy' && <p className="mt-1.5 text-xs text-ink-soft">The Copywriting Agent rewrites all copy sections together so they stay consistent.</p>}
        </div>
      )}
      <JsonEditor value={value} label={block.title || 'Content'} onChange={(v) => onEdit(block.path, v)} />
      {children}
    </section>
  )
}

function ImagePrompts({ data, onEdit, canGenerate }) {
  const [images, setImages] = useState({})
  const [loading, setLoading] = useState(null)
  const prompts = data.creative?.image_prompts || []
  const gen = async (i) => {
    setLoading(i)
    try { const r = await api.generateImage(prompts[i].prompt, '1024x1024'); setImages((x) => ({ ...x, [i]: r.image })) }
    catch (e) { toast(e.message, 'error') } finally { setLoading(null) }
  }
  return (
    <div className="space-y-4">
      {prompts.map((p, i) => (
        <div key={i} className="rounded-xl border border-line bg-violet-50/50 p-4">
          <div className="mb-2 flex items-center justify-between gap-2">
            <div className="font-bold">{p.label} <span className="ml-1 text-xs font-normal text-ink-faint">{p.aspect_ratio}</span></div>
            <div className="flex gap-2">
              <button className="btn-ghost btn btn-sm" onClick={async () => { await copyText(p.prompt); toast('Prompt copied') }}><Copy size={13} /> Copy prompt</button>
              {canGenerate && <button className="btn-primary btn btn-sm" disabled={loading === i} onClick={() => gen(i)}>{loading === i ? <Loader2 size={13} className="animate-spin" /> : <ImageIcon size={13} />} Generate image</button>}
            </div>
          </div>
          <JsonEditor value={p.prompt} label={`Prompt ${i + 1}`} onChange={(v) => onEdit(['creative', 'image_prompts', i, 'prompt'], v)} />
          {images[i] && <img src={images[i]} alt={`Generated: ${p.label}`} className="mt-3 max-h-80 rounded-xl border border-line" />}
        </div>
      ))}
      {!canGenerate && <p className="text-xs text-ink-soft">Image generation is not configured, so these prompts are ready to paste into any image tool. Set <code>IMAGE_API_KEY</code> in <code>backend/.env</code> to generate images here.</p>}
    </div>
  )
}

function QAPanel({ qa }) {
  if (!qa || !qa.summary) return null
  const scores = Object.entries(qa.scores || {})
  return (
    <section className="card">
      <h2 className="flex items-center gap-2 text-lg font-bold"><ShieldCheck size={18} className={qa.approved ? 'text-emerald-600' : 'text-amber-600'} /> Quality review: {qa.approved ? 'approved' : 'needs attention'}</h2>
      <p className="mt-1 text-sm text-ink-soft">{qa.summary}</p>
      {scores.length > 0 && <div className="mt-3 flex flex-wrap gap-2">{scores.map(([k, v]) => <span key={k} className="rounded-full bg-violet-100 px-3 py-1 text-xs font-semibold text-violet-700">{humanize(k)}: {v == null ? 'not checked' : `${v}/10`}</span>)}</div>}
      {qa.issues?.length > 0 && (
        <ul className="mt-3 space-y-1.5 text-sm">{qa.issues.map((i, n) => (
          <li key={n}><b className={i.severity === 'high' ? 'text-red-600' : i.severity === 'medium' ? 'text-amber-600' : 'text-ink-soft'}>{i.severity}</b> · <span className="text-ink-faint">{i.location}</span> — {i.problem} {i.fix && <span className="text-ink-soft">Fix: {i.fix}</span>}</li>
        ))}</ul>
      )}
      {qa.auto_fixes?.length > 0 && <p className="mt-3 text-xs text-ink-soft">Applied automatically: {qa.auto_fixes.join(', ')}</p>}
    </section>
  )
}

function toMarkdown(c) {
  const d = c.data
  const out = [`# ${c.name}`, `*${c.content_type} · ${c.objective} · generated ${fmtDate(c.created_at)}${d.mode === 'demo' ? ' (demo mode)' : ''}*`]
  TABS.forEach((t) => {
    out.push(`\n## ${t.label}`)
    t.blocks.forEach((b) => { const v = getIn(d, b.path); if (v && (typeof v !== 'object' || Object.keys(v).length)) out.push((b.title ? `### ${b.title}\n` : '') + toText(v)) })
  })
  return out.join('\n')
}

export default function Results() {
  const { id } = useParams()
  const nav = useNavigate()
  const { config } = useOutletContext() || {}
  const [camp, setCamp] = useState(null)
  const [data, setData] = useState(null)
  const [tab, setTab] = useState(TABS[0].id)
  const [dirty, setDirty] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => { api.campaign(id).then((c) => { setCamp(c); setData(c.data) }).catch((e) => setError(e.message)) }, [id])
  if (error) return <div className="card text-red-600">{error} <Link to="/history" className="font-semibold underline">Back to history</Link></div>
  if (!camp || !data) return <p className="text-ink-soft">Loading campaign…</p>

  const active = TABS.find((t) => t.id === tab)
  const edit = (path, v) => { setData((d) => setIn(d, path, v)); setDirty(true) }
  const save = async () => { try { await api.saveCampaign(id, data); setDirty(false); toast('Campaign saved') } catch (e) { toast(e.message, 'error') } }
  const regenerate = async (agent, note) => {
    setBusy(true)
    try {
      if (dirty) { await api.saveCampaign(id, data); setDirty(false) }
      const r = await api.regenerate(Number(id), agent, note)
      setData(r.data); toast('Section regenerated')
    } catch (e) { toast(e.message, 'error') } finally { setBusy(false) }
  }
  const remove = async () => {
    if (!window.confirm(`Delete “${camp.name}”? This cannot be undone.`)) return
    try { await api.deleteCampaign(id); toast('Campaign deleted'); nav('/history') } catch (e) { toast(e.message, 'error') }
  }
  const empty = (b) => { const top = data[b.path[0]]; return !top || (typeof top === 'object' && !Object.keys(top).length) }
  const slug = camp.name.toLowerCase().replace(/[^a-z0-9]+/g, '-')

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">{camp.name}</h1>
          <p className="mt-1 text-sm text-ink-soft">{camp.content_type} · {camp.objective} · {camp.input.tone} · {camp.input.language} · {fmtDate(camp.created_at)}</p>
          <span className={`mt-2 inline-block rounded-full px-3 py-1 text-xs font-semibold ${data.mode === 'demo' ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'}`}>
            {data.mode === 'demo' ? 'Demo mode: template output, not AI-generated' : `Generated live by ${data.model}`}
          </span>
        </div>
        <div className="flex flex-wrap gap-2">
          <button className="btn-primary btn btn-sm" onClick={save} disabled={!dirty}><Save size={14} /> {dirty ? 'Save changes' : 'Saved'}</button>
          <button className="btn-ghost btn btn-sm" onClick={() => download(`${slug}.md`, toMarkdown({ ...camp, data }))}><Download size={14} /> Markdown</button>
          <button className="btn-ghost btn btn-sm" onClick={() => download(`${slug}.json`, JSON.stringify({ input: { ...camp.input, image_data: undefined }, campaign: data }, null, 2), 'application/json')}><Download size={14} /> JSON</button>
          <button className="btn-ghost btn btn-sm text-red-600" onClick={remove}><Trash2 size={14} /> Delete</button>
        </div>
      </div>

      <QAPanel qa={data.qa} />

      <div className="grid gap-6 lg:grid-cols-[230px_1fr]">
        <nav className="flex gap-1.5 overflow-x-auto lg:flex-col lg:overflow-visible" aria-label="Campaign sections" role="tablist">
          {TABS.map((t, i) => (
            <button key={t.id} role="tab" aria-selected={tab === t.id} onClick={() => setTab(t.id)}
                    className={`shrink-0 rounded-xl px-3.5 py-2.5 text-left text-sm font-semibold transition ${tab === t.id ? 'bg-violet-600 text-white' : 'bg-white text-ink-soft hover:bg-violet-100'}`}>
              {i + 1}. {t.label}
            </button>
          ))}
        </nav>

        <div className="card space-y-8" role="tabpanel">
          <h2 className="text-xl font-bold">{active.label}</h2>
          {active.preview && !empty(active.blocks[0]) && <ConceptPreview creative={data.creative} copy={data.copy} name={camp.name} />}
          {active.images ? (
            empty(active.blocks[0]) ? <p className="text-ink-soft">Not generated for this content type. Create a Poster Concept or Complete Campaign to include it.</p> :
              <ImagePrompts data={data} onEdit={edit} canGenerate={!!config?.image_generation} />
          ) : active.blocks.map((b) => empty(b)
            ? <p key={b.path.join('.')} className="text-ink-soft">Not generated for this content type. Create a Complete Campaign to include it.</p>
            : <Block key={b.path.join('.')} block={b} data={data} onEdit={edit} onRegenerate={regenerate} busy={busy} />)}
          {active.id === 'prompts' && !empty(active.blocks[0]) && (
            <div><button className="btn-ghost btn btn-sm" disabled={busy} onClick={() => regenerate('creative', '')}><RefreshCw size={13} className={busy ? 'animate-spin' : ''} /> Regenerate with the Creative Director</button></div>
          )}
        </div>
      </div>
    </div>
  )
}

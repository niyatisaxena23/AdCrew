import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ImagePlus, Sparkles, Wand2, X } from 'lucide-react'
import { AGE_GROUPS, CONTENT_TYPES, CUSTOMER_TYPES, LANGUAGES, OBJECTIVES, PLATFORMS, SAMPLE_PRODUCT, TONES } from '../constants'
import { api } from '../services/api'
import { toast } from '../utils'

const EMPTY = {
  product_name: '', category: '', description: '', features: '', benefits: '', price: '', image_data: '',
  age_group: '', gender: '', location: '', interests: '', customer_type: '', audience_description: '',
  objective: 'Sales', tone: 'Friendly', language: 'English', platforms: ['Instagram'], content_type: 'Complete Campaign',
}
const REQUIRED = { product_name: 'Product name', category: 'Category', description: 'Description', age_group: 'Age group', location: 'Location', customer_type: 'Customer type' }

function Field({ label, error, optional, children }) {
  return (
    <div>
      <label className="label">{label}{optional && <span className="ml-1 font-normal text-ink-faint">(optional)</span>}</label>
      {children}
      {error && <p className="mt-1 text-xs text-red-600" role="alert">{error}</p>}
    </div>
  )
}

function Segmented({ options, value, onChange, label }) {
  return (
    <div className="flex flex-wrap gap-2" role="radiogroup" aria-label={label}>
      {options.map((o) => (
        <button key={o} type="button" role="radio" aria-checked={value === o} onClick={() => onChange(o)} className={`chip ${value === o ? 'chip-on' : 'chip-off'}`}>{o}</button>
      ))}
    </div>
  )
}

export default function Create() {
  const nav = useNavigate()
  const [f, setF] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setF((x) => ({ ...x, [k]: e.target ? e.target.value : e }))

  const validate = () => {
    const e = {}
    Object.entries(REQUIRED).forEach(([k, l]) => { if (!f[k].trim()) e[k] = `${l} is required` })
    if (f.description.trim() && f.description.trim().length < 10) e.description = 'Add a little more detail (at least 10 characters)'
    if (!f.platforms.length) e.platforms = 'Select at least one platform'
    setErrors(e)
    return !Object.keys(e).length
  }

  const onImage = (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    if (!file.type.startsWith('image/')) return toast('Please choose an image file', 'error')
    if (file.size > 1.8 * 1024 * 1024) return toast('Image must be under 1.8 MB', 'error')
    const r = new FileReader()
    r.onload = () => setF((x) => ({ ...x, image_data: r.result }))
    r.readAsDataURL(file)
  }

  const submit = async (ev) => {
    ev.preventDefault()
    if (!validate()) return toast('Please fix the highlighted fields', 'error')
    setBusy(true)
    try {
      const payload = { ...f, price: f.price.trim() || null, gender: f.gender || null, image_data: f.image_data || null }
      const { run_id } = await api.generate(payload)
      nav(`/run/${run_id}`)
    } catch (err) { toast(err.message, 'error'); setBusy(false) }
  }

  const togglePlatform = (p) => setF((x) => ({ ...x, platforms: x.platforms.includes(p) ? x.platforms.filter((i) => i !== p) : [...x.platforms, p] }))
  const err = (k) => errors[k]

  return (
    <form onSubmit={submit} className="mx-auto max-w-4xl space-y-6" noValidate>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div><h1 className="text-3xl font-bold">New campaign</h1><p className="mt-1 text-ink-soft">The more specific you are, the sharper the ads.</p></div>
        <button type="button" className="btn-ghost btn btn-sm" onClick={() => { setF({ ...EMPTY, ...SAMPLE_PRODUCT, platforms: ['Instagram', 'X', 'LinkedIn'] }); setErrors({}) }}><Wand2 size={14} /> Use a sample product</button>
      </div>

      <section className="card space-y-5">
        <h2 className="text-lg font-bold">Product information</h2>
        <div className="grid gap-5 md:grid-cols-2">
          <Field label="Product name" error={err('product_name')}><input className="input" value={f.product_name} onChange={set('product_name')} maxLength={120} /></Field>
          <Field label="Product category" error={err('category')}><input className="input" placeholder="e.g. Footwear, SaaS, Skincare" value={f.category} onChange={set('category')} /></Field>
        </div>
        <Field label="Product description" error={err('description')}><textarea className="input" rows={3} value={f.description} onChange={set('description')} /></Field>
        <div className="grid gap-5 md:grid-cols-2">
          <Field label="Product features" optional><textarea className="input" rows={3} placeholder="One per line or comma-separated" value={f.features} onChange={set('features')} /></Field>
          <Field label="Product benefits" optional><textarea className="input" rows={3} placeholder="What the customer gains" value={f.benefits} onChange={set('benefits')} /></Field>
        </div>
        <div className="grid gap-5 md:grid-cols-2">
          <Field label="Price" optional><input className="input" placeholder="e.g. ₹3,499" value={f.price} onChange={set('price')} /></Field>
          <Field label="Product image" optional>
            {f.image_data ? (
              <div className="flex items-center gap-3"><img src={f.image_data} alt="Product preview" className="h-16 w-16 rounded-lg border border-line object-cover" />
                <button type="button" className="btn-ghost btn btn-sm" onClick={() => setF((x) => ({ ...x, image_data: '' }))}><X size={14} /> Remove</button></div>
            ) : (
              <label className="btn-ghost btn cursor-pointer"><ImagePlus size={16} /> Upload image<input type="file" accept="image/*" className="sr-only" onChange={onImage} /></label>
            )}
            <p className="mt-1 text-xs text-ink-faint">Shown with the campaign as a preview; agents work from your written description.</p>
          </Field>
        </div>
      </section>

      <section className="card space-y-5">
        <h2 className="text-lg font-bold">Target audience</h2>
        <div className="grid gap-5 md:grid-cols-3">
          <Field label="Age group" error={err('age_group')}><select className="input" value={f.age_group} onChange={set('age_group')}><option value="">Select…</option>{AGE_GROUPS.map((a) => <option key={a}>{a}</option>)}</select></Field>
          <Field label="Gender" optional><select className="input" value={f.gender} onChange={set('gender')}><option value="">Any</option><option>Female</option><option>Male</option><option>Non-binary</option></select></Field>
          <Field label="Location" error={err('location')}><input className="input" placeholder="City or country" value={f.location} onChange={set('location')} /></Field>
        </div>
        <div className="grid gap-5 md:grid-cols-2">
          <Field label="Customer type" error={err('customer_type')}><select className="input" value={f.customer_type} onChange={set('customer_type')}><option value="">Select…</option>{CUSTOMER_TYPES.map((a) => <option key={a}>{a}</option>)}</select></Field>
          <Field label="Interests" optional><input className="input" placeholder="travel, fitness, gaming" value={f.interests} onChange={set('interests')} /></Field>
        </div>
        <Field label="Target audience description" optional><textarea className="input" rows={2} value={f.audience_description} onChange={set('audience_description')} /></Field>
      </section>

      <section className="card space-y-6">
        <h2 className="text-lg font-bold">Advertisement preferences</h2>
        <Field label="Marketing objective"><Segmented label="Marketing objective" options={OBJECTIVES} value={f.objective} onChange={set('objective')} /></Field>
        <Field label="Advertising tone"><Segmented label="Advertising tone" options={TONES} value={f.tone} onChange={set('tone')} /></Field>
        <Field label="Content type"><Segmented label="Content type" options={CONTENT_TYPES} value={f.content_type} onChange={set('content_type')} /></Field>
        <div className="grid gap-5 md:grid-cols-[1fr_2fr]">
          <Field label="Language"><select className="input" value={f.language} onChange={set('language')}>{LANGUAGES.map((l) => <option key={l}>{l}</option>)}</select></Field>
          <Field label="Social media platforms" error={err('platforms')}>
            <div className="flex flex-wrap gap-2">{PLATFORMS.map((p) => (
              <button key={p} type="button" aria-pressed={f.platforms.includes(p)} onClick={() => togglePlatform(p)} className={`chip ${f.platforms.includes(p) ? 'chip-on' : 'chip-off'}`}>{p}</button>
            ))}</div>
          </Field>
        </div>
      </section>

      <div className="flex justify-end">
        <button className="btn-primary btn px-8 py-3 text-base" disabled={busy}><Sparkles size={18} />{busy ? 'Starting agents…' : 'Generate Advertisement'}</button>
      </div>
    </form>
  )
}

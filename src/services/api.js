// Thin REST client. All calls go to /api (proxied to FastAPI) — no keys or secrets in the browser.
async function request(path, options = {}) {
  let res
  try {
    res = await fetch(`/api${path}`, { headers: { 'Content-Type': 'application/json' }, ...options })
  } catch {
    throw new Error('Cannot reach the backend. Start it with: uvicorn main:app --port 8000')
  }
  const body = await res.json().catch(() => ({}))
  if (!res.ok) {
    const d = body.detail
    const msg = Array.isArray(d) ? d.map((e) => `${(e.loc || []).slice(1).join('.')}: ${e.msg}`).join('; ') : d
    throw new Error(msg || `Request failed (${res.status})`)
  }
  return body
}
const post = (p, b) => request(p, { method: 'POST', body: JSON.stringify(b) })

export const api = {
  config: () => request('/config'),
  dashboard: () => request('/dashboard'),
  agentsStatus: () => request('/agents/status'),
  generate: (payload) => post('/campaign/generate', payload),
  runStatus: (id) => request(`/campaign/runs/${id}`),
  regenerate: (campaign_id, section, instructions) => post('/campaign/regenerate', { campaign_id, section, instructions: instructions || null }),
  generateImage: (prompt, size) => post('/campaign/image', { prompt, size }),
  campaigns: (search = '') => request(`/campaigns?search=${encodeURIComponent(search)}`),
  campaign: (id) => request(`/campaigns/${id}`),
  saveCampaign: (id, data) => request(`/campaigns/${id}`, { method: 'PUT', body: JSON.stringify({ data }) }),
  deleteCampaign: (id) => request(`/campaigns/${id}`, { method: 'DELETE' }),
}

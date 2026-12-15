import { Link } from 'react-router-dom'
import { ArrowRight, Globe2, Layers, ListChecks, Repeat2, ShieldCheck, Target } from 'lucide-react'
import Logo from '../components/Logo'

const PIPE = [
  ['Product Analysis', 'finds the USPs'], ['Target Audience', 'maps pain points and tone'], ['Copywriting', 'writes headlines and slogans'],
  ['Social Media', 'fits each platform'], ['Creative Director', 'drafts visuals and image prompts'], ['Video Ad', 'scripts every scene'],
  ['Quality Assurance', 'checks claims and grammar'],
]

const FEATURES = [
  [Target, 'Audience-based personalisation', 'Age, location, interests and customer type shape every line, not just the tone.'],
  [Layers, 'Platform-specific versions', 'Instagram, Facebook, LinkedIn, YouTube, X and WhatsApp each get copy sized and styled for them.'],
  [Globe2, 'Multilingual output', 'Generate the whole campaign in Hindi, Tamil, Spanish, French and more.'],
  [Repeat2, 'Regenerate any section', 'Not happy with the slogans? Re-run only that agent, with your own instructions.'],
  [ShieldCheck, 'Built-in claim checking', 'A QA agent flags claims your product information does not support and trims posts to platform limits.'],
  [ListChecks, 'Saved campaign history', 'Every campaign is stored, editable, and downloadable as Markdown or JSON.'],
]

const STEPS = [
  ['Describe your product', 'Name, features, benefits and price. An image is optional.'],
  ['Choose who you are talking to', 'Pick the audience, tone, objective, language and platforms.'],
  ['Watch the agents work', 'Seven agents run in order and pass their findings along. You see each one’s status live.'],
  ['Edit, copy and download', 'Fine-tune any text, regenerate a section, then export the campaign.'],
]

export default function Landing() {
  return (
    <div className="bg-white">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-4 py-5">
        <Logo />
        <Link to="/dashboard" className="btn-ghost btn btn-sm">Open dashboard</Link>
      </header>

      <section className="mx-auto grid max-w-6xl items-center gap-12 px-4 pb-20 pt-10 lg:grid-cols-[1.1fr_.9fr]">
        <div>
          <h1 className="text-5xl font-extrabold leading-[1.02] sm:text-6xl">Create Smarter Ads. Faster Than Ever.</h1>
          <p className="mt-6 max-w-xl text-lg leading-relaxed text-ink-soft">
            Describe your product and your audience once. Seven specialised AI agents analyse, write, adapt for each platform,
            design, script and fact-check a complete advertising campaign for you.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Link to="/create" className="btn-primary btn px-6 py-3 text-base">Start Creating <ArrowRight size={18} /></Link>
            <a href="#architecture" className="btn-ghost btn px-6 py-3 text-base">See the architecture</a>
          </div>
          <p className="mt-4 text-sm text-ink-faint">AI-Based Product Advertisement Generator · multi-agent academic project</p>
        </div>

        <div className="rounded-3xl border border-line bg-violet-50/60 p-5" aria-label="The seven agents hand work to each other in order">
          <ol className="space-y-2">
            {PIPE.map(([name, does], i) => (
              <li key={name} className="pipe-row flex items-center gap-3 rounded-xl border border-line bg-white px-4 py-3" style={{ animationDelay: `${0.4 + i * 0.45}s`, opacity: 1 }}>
                <span className="pipe-dot h-2.5 w-2.5 rounded-full bg-[#D9D4EE]" style={{ animationDelay: `${0.4 + i * 0.45}s` }} />
                <span className="font-semibold">{name}</span>
                <span className="ml-auto text-sm text-ink-soft">{does}</span>
              </li>
            ))}
          </ol>
          <div className="mt-3 rounded-xl px-4 py-3 text-center text-sm font-semibold text-white" style={{ backgroundImage: 'linear-gradient(135deg,#6D4AFF,#2F6BFF)' }}>
            Shared campaign state — every agent reads and writes here
          </div>
        </div>
      </section>

      <section className="border-t border-line bg-violet-50/40 py-20">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="max-w-xl text-3xl font-bold">Everything a first campaign needs</h2>
          <div className="mt-10 grid gap-x-12 gap-y-8 md:grid-cols-2">
            {FEATURES.map(([Icon, title, text]) => (
              <div key={title} className="flex gap-4">
                <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-violet-600 text-white"><Icon size={19} /></span>
                <div><h3 className="font-bold">{title}</h3><p className="mt-1 text-ink-soft">{text}</p></div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-20">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="text-3xl font-bold">How it works</h2>
          <ol className="mt-10 grid gap-6 md:grid-cols-4">
            {STEPS.map(([t, d], i) => (
              <li key={t} className="relative rounded-2xl border border-line p-5">
                <span className="font-display text-3xl font-extrabold text-violet-600">{i + 1}</span>
                <h3 className="mt-3 font-bold">{t}</h3><p className="mt-1 text-sm text-ink-soft">{d}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section id="architecture" className="border-t border-line bg-ink py-20 text-white">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="text-3xl font-bold">Multi-agent architecture</h2>
          <p className="mt-3 max-w-2xl text-violet-200">
            An orchestrator built on LangGraph runs seven agents in sequence. Each has one job, reads the earlier agents’ outputs from the shared state,
            and writes structured JSON back. Failed calls are retried; the QA agent reviews the final result and repairs it.
          </p>
          <div className="mt-10 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {PIPE.map(([name, does], i) => (
              <div key={name} className="rounded-2xl border border-white/15 bg-white/5 p-4">
                <div className="text-sm text-violet-300">Agent {i + 1}</div>
                <div className="mt-1 font-display text-lg font-bold">{name}</div>
                <div className="text-sm text-violet-200">{does}</div>
              </div>
            ))}
            <Link to="/create" className="grid place-items-center rounded-2xl p-4 font-bold text-white" style={{ backgroundImage: 'linear-gradient(135deg,#6D4AFF,#2F6BFF)' }}>
              Run the pipeline <ArrowRight className="mt-1" />
            </Link>
          </div>
        </div>
      </section>
      <footer className="px-4 py-8 text-center text-sm text-ink-faint">AdCrew — AI-Based Product Advertisement Generator</footer>
    </div>
  )
}

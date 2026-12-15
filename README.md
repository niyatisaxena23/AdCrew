# AdCrew — AI-Based Product Advertisement Generator

A multi-agent AI system that turns product details and a target audience into a complete advertising campaign:
descriptions, headlines, slogans, platform-specific posts, visual concepts, image prompts and video scripts.
Built as an **Agentic AI** academic project with LangGraph, FastAPI and React.

## 1. Problem statement
Small businesses and students often lack the time, money or skills to write good advertising copy for several platforms.
A single chatbot prompt produces generic text, with no audience analysis, no platform adaptation and no quality control.

## 2. Objectives
1. Automate ad content generation with AI.
2. Produce descriptions, slogans, captions and video scripts.
3. Personalise content for the chosen audience.
4. Generate visual concepts and image prompts.
5. Support Instagram, Facebook, LinkedIn, YouTube, X and WhatsApp.
6. Cut the time, cost and effort of creating ads.

## 3. Proposed solution
An **orchestrator** (LangGraph `StateGraph`) delegates the work to **seven specialised agents** that run in sequence.
Each agent has one responsibility, receives the outputs of the earlier agents through a **shared state**, calls an LLM,
and returns **structured JSON**. Failed calls are retried; the final QA agent reviews and repairs the campaign.

## 4. Technologies
| Layer | Tools |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS, Lucide icons, React Router |
| Backend | Python, FastAPI, Pydantic (validation), httpx |
| Agent orchestration | LangGraph (shared state, sequential graph) |
| LLM | Anthropic Claude API, or any OpenAI-compatible API (configurable) |
| Images | Optional OpenAI-compatible image API; otherwise prompts + concept preview |
| Database | SQLite |

## 5. Multi-agent architecture

```mermaid
flowchart LR
  U[User / React UI] -->|POST /api/campaign/generate| API[FastAPI]
  API --> O{{LangGraph Orchestrator}}
  subgraph Shared["Shared workflow state (CampaignState)"]
    S[(input · product_analysis · audience · copy · social · creative · video · qa)]
  end
  O --> A1[1 Product Analysis]
  A1 --> A2[2 Target Audience]
  A2 --> A3[3 Copywriting]
  A3 --> A4[4 Social Media]
  A4 --> A5[5 Creative Director]
  A5 --> A6[6 Video Ad]
  A6 --> A7[7 Quality Assurance]
  A1 & A2 & A3 & A4 & A5 & A6 & A7 <-->|read earlier outputs / write own output| S
  A1 & A2 & A3 & A4 & A5 & A6 & A7 -->|JSON prompt| LLM[(LLM API)]
  A7 --> DB[(SQLite)]
  API -. poll run status .-> UI2[Agent execution page]
```

| # | Agent | Responsibility | Reads | Writes |
|---|---|---|---|---|
| 1 | Product Analysis | Features, benefits, USPs, category, marketing points | input | `product_analysis` |
| 2 | Target Audience | Interests, pain points, buying behaviour, tone, strategy | input, 1 | `audience` |
| 3 | Copywriting | Description, headlines, slogans, captions, CTAs, hashtags | input, 1, 2 | `copy` |
| 4 | Social Media | Per-platform versions (length, tone, hashtags, format) | input, 2, 3 | `social` |
| 5 | Creative Director | Visual concepts, palette, image-generation prompts, poster/banner ideas | input, 1, 2, 3 | `creative` |
| 6 | Video Advertisement | Scenes, voiceover, music, transitions, duration | input, 1, 2, 3, 5 | `video` |
| 7 | Quality Assurance | Grammar, consistency, audience fit, unsupported claims, platform limits; applies fixes | everything | `qa` (+ corrected `copy`, `social`) |

**How QA works.** Deterministic rules run first (absolute claims such as “guaranteed” or “#1” that the product text does not support;
platform limits such as X ≤ 280 characters). The LLM then reviews language and relevance and proposes revisions, which are merged.
Length limits are enforced in code afterwards, so they hold even if the model gets them wrong.

## 6. Workflow

```mermaid
flowchart TD
  A([User submits product + audience + preferences]) --> B[Validate input · Pydantic]
  B -->|invalid| X[422 with field errors]
  B --> C[Create run · return run_id]
  C --> D[LangGraph: product_analysis]
  D --> E[audience] --> F[copy] --> G[social]
  G --> H{content type?}
  H -->|Text| J[skip creative + video]
  H -->|Poster| K[creative · skip video]
  H -->|Video| L[skip creative · video]
  H -->|Complete| M[creative → video]
  J & K & L & M --> N[Quality Assurance + auto-fix]
  N --> O[(Save campaign · SQLite)]
  O --> P([UI shows results: edit · regenerate · copy · download])
  D & E & F & G & K & L & M -. LLM error .-> R{retries left?}
  R -->|yes: backoff| D
  R -->|no| Z[Mark agent Failed · stop run · show error]
```

Error handling: every agent call is retried (`AGENT_MAX_RETRIES`, default 2) with backoff; invalid JSON counts as a failure.
If QA itself fails, the campaign is still returned, marked as unreviewed. Any other agent failing stops the run with a clear message.

## 7. Installation

Prerequisites: Python 3.10+, Node.js 18+.

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                    # then add your API key (see below)
uvicorn main:app --reload --port 8000

# Frontend (second terminal)
cd frontend
npm install
npm run dev                                             # http://localhost:5173
```

Single-server option: `cd frontend && npm run build`, then run the backend; it serves `frontend/dist` at http://localhost:8000.

### Environment variables (`backend/.env`)
| Variable | Purpose |
|---|---|
| `LLM_PROVIDER` | `anthropic`, `openai` (any OpenAI-compatible API) or `demo` |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | Claude access (default model `claude-sonnet-5-5`; change it to any model you have access to) |
| `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` | OpenAI-compatible provider |
| `IMAGE_API_KEY`, `IMAGE_API_BASE`, `IMAGE_MODEL` | Optional image generation |
| `DATABASE_PATH`, `CORS_ORIGINS`, `AGENT_MAX_RETRIES` | App settings |

API keys stay in the backend; the browser only talks to `/api`.

### Demo mode
With no API key the app falls back to **demo mode**: template-based output derived from your form, **not AI-generated**.
It is labelled with a banner on every page and a badge on each campaign. It exists so the UI and pipeline can be shown offline;
use a real key for the project demonstration. In demo mode the QA agent only runs its rule-based checks and says so.

## 8. API documentation
Interactive docs: http://localhost:8000/docs

| Method & path | Description |
|---|---|
| `POST /api/campaign/generate` | Validate input and start the workflow. Returns `{run_id}` (202) |
| `GET /api/campaign/runs/{run_id}` | Per-agent status (`waiting/processing/completed/failed/skipped`), summaries, errors, attempts, `campaign_id` when done |
| `POST /api/campaign/regenerate` | `{campaign_id, section, instructions?}` re-runs one agent (`product_analysis`, `audience`, `copy`, `social`, `creative`, `video`) |
| `POST /api/campaign/image` | `{prompt, size}` generates an image if `IMAGE_API_KEY` is set (503 otherwise) |
| `GET /api/campaigns?search=` | List saved campaigns |
| `GET /api/campaigns/{id}` | One campaign (input + generated data) |
| `PUT /api/campaigns/{id}` | Save edits `{data}` |
| `DELETE /api/campaigns/{id}` | Delete a campaign |
| `GET /api/agents/status` | Agent list with run statistics and active runs |
| `GET /api/config`, `/api/dashboard`, `/api/health` | Mode/provider info, dashboard data, health check |

`generate` is asynchronous so the UI can show live agent progress: the frontend polls the run endpoint every 700 ms.

## 9. Testing
```bash
cd backend && pytest -q
```
7 tests (demo mode, temp database, no network): input validation, full 7-agent run, CRUD, regenerate/edit/delete, content-type skipping,
unsupported-claim detection, endpoints, JSON parsing, and a **mocked live-LLM run** that checks prompting, JSON coercion,
agent retry after a bad response, QA revisions being applied, and platform limits being enforced.

Manual test cases (use “Use a sample product” on the form): 1) Complete Campaign with all six platforms; 2) Text Advertisement
(creative and video agents show *Skipped*); 3) Hindi output with a real key; 4) submit an empty form (inline validation);
5) stop the backend mid-run (clear connection error); 6) edit a headline, save, reload; 7) regenerate slogans with the instruction “shorter”.

## 10. Sample output
`docs/sample_output_demo.json` holds a real run captured in **demo mode** (so template-based). Excerpt:

```
Headline : Lumi Desk Lamp walked in and everything got easier
Agents   : Product Analysis → Target Audience → Copywriting → Social Media → Creative Director → Video Ad → QA (all completed)
```
Run it once with your API key and replace this section with your own real LLM output for the report.

## 11. Project structure
```
backend/  main.py · config.py · database.py · models/schemas.py
          agents/ (7 agents + base.py) · orchestration/ (state.py, workflow.py)
          routes/ (campaign.py, agents.py) · services/ (llm.py, image_service.py, text_utils.py) · tests/
frontend/ src/ pages/ components/ services/api.js · App.jsx · main.jsx
docs/     sample_output_demo.json
```

## 12. Limitations and future enhancements
- Agents run sequentially; Social, Creative and Video could run in parallel after Copywriting.
- Uploaded product images are stored and shown but not analysed; a vision step could feed the Product Analysis Agent.
- No user accounts yet (history is per installation). Add authentication and per-user campaigns.
- Planned: A/B variation scoring, direct publishing to platforms, brand-voice memory, analytics feedback loop, streaming (SSE) status.
- QA reduces, but cannot eliminate, inaccurate claims; a human should review before publishing.

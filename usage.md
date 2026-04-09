# MiroFish — Usage Guide

A practical guide for loading, starting, and using MiroFish, plus recommendations, output format, and headless operation.

## 1. What it is

MiroFish is a multi-agent AI prediction engine. You feed it **seed material** (news, reports, novels, policy drafts) and describe in natural language what you want to predict. It spins up a simulated world of agents with memory and personalities (powered by the OASIS framework), runs social simulations, and returns a prediction report plus an interactive digital world you can explore and chat with.

- Frontend: Vue app on `http://localhost:3000`
- Backend API: Python (uv-managed) on `http://localhost:5001`
- Simulation engine: OASIS (camel-ai)
- Memory: Zep Cloud

## 2. Prerequisites

| Tool     | Version        | Check              |
|----------|----------------|--------------------|
| Node.js  | ≥ 18           | `node -v`          |
| Python   | ≥ 3.11, ≤ 3.12 | `python --version` |
| uv       | latest         | `uv --version`     |
| Docker   | (optional)     | `docker -v`        |

You also need API keys for:
- An **LLM** with an OpenAI-compatible endpoint (Alibaba Qwen-plus via Bailian is recommended by the authors).
- **Zep Cloud** (free tier is enough to start): https://app.getzep.com/

## 3. Load / Install

```bash
# Clone (already done if you're reading this inside the repo)
git clone https://github.com/666ghj/MiroFish
cd MiroFish

# Configure env
cp .env.example .env
# then edit .env — see Section 11 for provider-specific instructions

# Install everything (root + frontend + backend via uv)
npm run setup:all
```

Or in two steps:
```bash
npm run setup          # node deps (root + frontend)
npm run setup:backend  # uv sync for backend (requires Python 3.11 or 3.12)
```

## 4. Start

### Option A — Source (recommended for development)

```bash
npm run dev
```
Runs backend and frontend together via `concurrently`.

- UI: http://localhost:3000
- API: http://localhost:5001

Individually:
```bash
npm run backend    # Python backend only (cd backend && uv run python run.py)
npm run frontend   # Vue dev server only
```

### Option B — Docker (cleanest first run)

```bash
cp .env.example .env   # fill in keys
docker compose up -d
```
Maps the same ports (`3000`, `5001`) and reads `.env` from the repo root. Use `docker compose logs -f` to follow logs, `docker compose down` to stop.

## 5. Using it

1. Open http://localhost:3000
2. Upload seed materials — e.g. a report, article, novel, or dataset summary.
3. Describe your prediction goal in natural language (“simulate public reaction over 30 rounds”, “deduce the ending”, “predict market sentiment”, etc.).
4. MiroFish:
   - Extracts entities and builds a GraphRAG
   - Generates agent personas and injects them into OASIS
   - Runs the simulation
   - Invokes a ReportAgent to synthesize findings
5. Explore the resulting digital world: chat with individual agents, query the ReportAgent, iterate.

## 6. Output format

MiroFish produces two complementary outputs:

- **Prediction report** — a structured, human-readable report from the ReportAgent (rendered in the UI). It is generated from tool calls over the post-simulation environment, so it includes narrative summary, key events, agent-level evidence, and conclusions tied to your prediction question.
- **Interactive digital world** — a persistent state containing:
  - Agent personas and their long-term memory (stored in Zep)
  - The GraphRAG / entity-relationship graph built from your seeds
  - Simulation timeline / round-by-round interactions
  - Chat endpoints for talking to any agent or the ReportAgent

The backend exposes this via the REST API on `:5001` (JSON), and the frontend is a viewer/controller over that API. If you want the exact schema, hit the backend routes directly (see `backend/` source, entry point `backend/run.py`) — the payloads are JSON and are what the Vue app consumes.

## 7. Headless operation

**Yes, it can run headless.** The frontend is only a UI layer over the backend API.

Options:
- **Backend-only dev**: `npm run backend` (or `cd backend && uv run python run.py`) and drive it over HTTP on `:5001`.
- **Docker detached**: `docker compose up -d` already runs in the background; if you don’t need the UI, you can skip exposing port 3000 or just ignore it and talk to `:5001` directly.
- **Server deployment**: run only the backend container/process on a server and call its API from your own scripts, pipelines, or another UI. Zep Cloud handles memory, so no local DB is required.

For a truly automated pipeline, script the flow: POST the seed material + prompt to the backend, poll for completion, then fetch the report JSON.

## 8. Recommendations

- **Start small.** Simulations are token-heavy. The authors recommend **fewer than 40 rounds** for your first runs. Scale up only after validating the prompt and seed quality.
- **Use Qwen 2.5 72B Instruct** as your model — it handles multi-agent reasoning, tool calling, and ReACT patterns well. Works via OpenRouter (cloud) or locally (MLX 4-bit on Apple Silicon).
- **Prefer Docker for the first run** to avoid Python/uv/Node version mismatches; switch to source mode once you want to hack on it.
- **Pin Python to 3.11 or 3.12.** 3.13+ will fail to build `tiktoken`. Use `pyenv` or `uv python install 3.12` if needed.
- **Keep `.env` out of git** (it already is in `.gitignore`) and rotate keys if you share the repo.
- **Quality of seeds > quantity.** One well-structured report beats a dump of raw text. The GraphRAG step benefits from clear entities and relationships.
- **Monitor backend logs** (`:5001`) during long simulations — OASIS runs can stall on rate limits or malformed LLM output; logs surface this fastest.
- **Budget guardrails.** Set per-key spending limits at your LLM provider before running multi-hundred-round simulations.
- **Free Zep tier is fine** for experimentation; upgrade only if you run many concurrent simulations.
- **Back up interesting runs.** The digital world is valuable state — export or snapshot anything you want to revisit.

## 9. Troubleshooting

- `uv: command not found` → install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Python version error during `uv sync` → `uv python install 3.12 && uv sync`
- Port 3000 or 5001 already in use → kill the other process or change the port in `frontend/` / `backend/run.py`
- LLM 401/403 → re-check `LLM_API_KEY` and `LLM_BASE_URL` in `.env`
- Simulation hangs → check backend logs; usually LLM rate limit or malformed tool-call output. Reduce rounds, retry.
- Docker can’t read `.env` → make sure it lives at the repo root, not inside `backend/`.

## 10. Fork Modifications (this fork)

This fork applies the following changes on top of the upstream MiroFish codebase:

### 10.1 Dual LLM Provider Routing

A single `.env` switch controls where all LLM calls go — local model server or OpenRouter cloud API. **No code changes** are needed when switching providers; just edit one line in `.env` and restart.

```
LLM_PROVIDER=openrouter    # or "local"
```

#### OpenRouter (cloud)

```env
LLM_PROVIDER=openrouter
LLM_OPENROUTER_API_KEY=sk-or-v1-your-key-here
LLM_OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
LLM_OPENROUTER_MODEL_NAME=qwen/qwen-2.5-72b-instruct
```

Other good OpenRouter models:
| Model | Cost | Notes |
|-------|------|-------|
| `qwen/qwen-2.5-72b-instruct` | ~$0.30/M input | Best balance of quality, cost, and tool-calling |
| `mistralai/mistral-large-2411` | ~$2/M input | Stronger reasoning, 4-7x more expensive |
| `meta-llama/llama-3.3-70b-instruct` | ~$0.30/M input | Good alternative if Qwen is congested |

#### Local (MLX / LM Studio / Ollama / vLLM)

```env
LLM_PROVIDER=local
LLM_LOCAL_API_KEY=not-needed
LLM_LOCAL_BASE_URL=http://localhost:1234/v1
LLM_LOCAL_MODEL_NAME=qwen2.5-72b-instruct
```

**Recommended local setup (Apple Silicon, 128 GB RAM):**

1. Install [LM Studio](https://lmstudio.ai/) or use `mlx_lm.server`
2. Download **Qwen2.5-72B-Instruct MLX 4-bit** (~40 GB)
3. Start the server on port 1234 (LM Studio default)
4. Set `LLM_PROVIDER=local` in `.env`

Performance on M5 Max (128 GB): ~10-14 tok/s. The entire model fits in unified memory with ~80 GB headroom for KV cache and system use.

**How it works:** `backend/app/config.py` contains a `_resolve_llm_provider()` function that reads `LLM_PROVIDER` at startup and sets `Config.LLM_API_KEY`, `Config.LLM_BASE_URL`, and `Config.LLM_MODEL_NAME` from the matching env block. All downstream code (LLMClient, OASIS scripts, report agent) reads from `Config` — they don't know or care which provider is active.

### 10.2 Full English-ification

All LLM-facing prompts, system messages, tool descriptions, and backend logs/comments have been translated to English. The Vue frontend is hardcoded to English (`Accept-Language: en`, language switcher hidden). This means:

- **Report output** is always in English regardless of model
- **Agent personas** are generated with English-language prompts
- **Backend logs** are in English for easier debugging
- **Code comments and docstrings** are in English throughout

The translation files in `locales/` still exist (Chinese `zh.json`, English `en.json`), but the frontend always requests `en`.

### 10.3 Bug Fixes

- **Zep query length limit**: Queries to Zep's graph search API are now truncated to 400 characters (Zep's limit) before sending. Previously, long queries caused HTTP 400 errors with 3 wasted retries (~8 seconds).
- **HTTP 400 retry skip**: `_call_with_retry()` in `zep_tools.py` now detects HTTP 400 (bad request) and skips retries, falling through to local search immediately.
- **OASIS config consolidation**: Simulation scripts (`run_parallel_simulation.py`, `run_twitter_simulation.py`, `run_reddit_simulation.py`) now import from `app.config.Config` instead of reading raw env vars directly. This ensures they respect the provider switch.

### 10.4 File Changes Summary

| Area | Files Modified | What Changed |
|------|---------------|--------------|
| Config / Provider routing | `config.py`, `.env.example` | Dual-provider resolver |
| LLM Prompts (critical) | `report_agent.py`, `ontology_generator.py`, `simulation.py`, `simulation_config_generator.py`, `oasis_profile_generator.py` | All system prompts → English |
| Memory tools | `zep_tools.py`, `zep_graph_memory_updater.py`, `zep_entity_reader.py` | English + query truncation fix |
| Simulation scripts | 3 files in `backend/scripts/` | Config consolidation + English |
| Backend utilities | `llm_client.py`, `logger.py`, `retry.py`, `file_parser.py`, `locale.py`, `zep_paging.py` | English logs/comments |
| API routes | `report.py`, `graph.py`, `simulation.py` | English |
| Frontend | `i18n/index.js`, `api/index.js`, `LanguageSwitcher.vue` | Hardcoded to English |

---

## 11. References

- Repo (upstream): https://github.com/666ghj/MiroFish
- Live demo: https://666ghj.github.io/mirofish-demo/
- OASIS engine: https://github.com/camel-ai/oasis
- Zep Cloud: https://app.getzep.com/
- OpenRouter: https://openrouter.ai/
- LM Studio: https://lmstudio.ai/
- MLX Community (Hugging Face): https://huggingface.co/mlx-community

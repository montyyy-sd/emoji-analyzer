# Emotion Analyser — Text to Emoji Platform

A production-grade **text → emoji** platform powered by a **multi-agent LangGraph** pipeline.  
Paste any text and the system will summarise it, classify the dominant emotion, map it to an emoji, and explain its reasoning — all validated by an evaluator agent with a retry loop.

---

## Tech Stack

| Layer        | Technology                            |
| ------------ | ------------------------------------- |
| Frontend     | Next.js 15, React 19, Tailwind CSS 4  |
| Backend      | Python 3.11+, FastAPI, Uvicorn        |
| Orchestration| LangGraph (StateGraph)                |
| LLM          | OpenAI (`gpt-4o-mini` by default)     |
| Validation   | Pydantic v2                           |

---

## Architecture

```
User Input  ──▶  Next.js UI  ──▶  /v1/emotionAnalyser (FastAPI)
                                        │
                                   Service Layer
                                        │
                              ┌─────────▼──────────┐
                              │   LangGraph Graph   │
                              │                     │
                              │  ┌───────────────┐  │
                              │  │ 1. Summarizer  │──┤
                              │  └───────────────┘  │
                              │         │           │
                              │  ┌───────────────┐  │
                              │  │ 2. Classifier  │──┤
                              │  └───────────────┘  │
                              │         │           │
                              │  ┌───────────────┐  │
                              │  │ 3. Emoji Map   │──┤
                              │  └───────────────┘  │
                              │         │           │
                              │  ┌───────────────┐  │
                              │  │ 4. Reasoner    │──┤
                              │  └───────────────┘  │
                              │         │           │
                              │  ┌───────────────┐  │
                              │  │ 5. Evaluator   │──┤
                              │  └───────┬───────┘  │
                              │     pass │ fail     │
                              │     END  └──▶ retry │
                              └─────────────────────┘
```

### Agent Responsibilities

| # | Agent        | Input                       | Output                          |
|---|------------- | --------------------------- | ------------------------------- |
| 1 | Summarizer   | `user_input`                | `summarized_text` (4 lines)     |
| 2 | Classifier   | `summarized_text`           | `emotion` (single label)        |
| 3 | Emoji Mapper | `emotion`                   | `emoji`                         |
| 4 | Reasoner     | summary + emotion + emoji   | `reason` + `accuracy_score`     |
| 5 | Evaluator    | all above                   | pass → END / fail → retry at 1  |

Retry fires when `accuracy_score < 60%`, up to `MAX_RETRIES` (default 3).

---

## Project Structure

```
interview/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py            # POST /v1/emotionAnalyser
│   │   ├── agent/
│   │   │   ├── agents/              # One file per agent
│   │   │   │   ├── summarizer.py    # Agent 1 — 4-line summary
│   │   │   │   ├── classifier.py    # Agent 2 — emotion label
│   │   │   │   ├── emoji_mapper.py  # Agent 3 — emoji mapping
│   │   │   │   ├── reasoner.py      # Agent 4 — reasoning + score
│   │   │   │   └── evaluator.py     # Agent 5 — quality gate
│   │   │   ├── base.py              # Abstract BaseAgent class
│   │   │   ├── graph.py             # LangGraph wiring only
│   │   │   ├── llm.py              # Async OpenAI helper + retry
│   │   │   ├── prompts.py          # System prompts for all agents
│   │   │   └── state.py            # EmotionGraphState (TypedDict)
│   │   ├── core/
│   │   │   ├── config.py           # Pydantic Settings (.env)
│   │   │   ├── models.py           # API request/response schemas
│   │   │   └── exceptions.py       # Custom HTTP exceptions
│   │   ├── service/
│   │   │   └── emotion_service.py  # API → Graph bridge
│   │   ├── observability/
│   │   │   ├── logger.py           # Structured logging + agent tracer
│   │   │   └── middleware.py       # Request-ID + latency middleware
│   │   └── main.py                 # FastAPI app with lifespan
│   ├── .env
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                    # Next.js App Router pages
│   │   ├── components/
│   │   │   ├── EmotionForm.tsx     # Input form + submit
│   │   │   ├── ResultCard.tsx      # Emoji, summary, accuracy display
│   │   │   └── Spinner.tsx         # Reusable loading spinner
│   │   ├── hooks/
│   │   │   └── useEmotionAnalyser.ts  # Business logic hook
│   │   └── lib/
│   │       └── api.ts              # Typed API client + error class
│   ├── .env.local
│   └── package.json
└── README.md
```

---

## API Contract

### `POST /v1/emotionAnalyser`

**Request**
```json
{ "text": "string (1–5 000 chars)" }
```

**Response**
```json
{
  "user_input": "original text",
  "summarized_text": "4-line summary",
  "emotion": "joy",
  "emoji": "😊",
  "reason": "The text expresses …",
  "accuracy_score": 85.0
}
```

---

## Quick Start

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set your OpenAI key in .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev          # http://localhost:3000
```

---

## Environment Variables

### Backend (`.env`)

| Variable              | Required | Default       |
| --------------------- | -------- | ------------- |
| `OPENAI_API_KEY`      | Yes      | —             |
| `OPENAI_MODEL`        | No       | `gpt-4o-mini` |
| `OPENAI_TEMPERATURE`  | No       | `0.3`         |
| `MAX_RETRIES`         | No       | `3`           |
| `ACCURACY_THRESHOLD`  | No       | `60.0`        |
| `LOG_LEVEL`           | No       | `INFO`        |

### Frontend (`.env.local`)

| Variable                  | Default                  |
| ------------------------- | ------------------------ |
| `NEXT_PUBLIC_API_BASE_URL`| `http://localhost:8000`  |

---

## Architectural Tradeoffs

### 1. Sequential Agent Pipeline vs. Parallel Fan-out

**Chosen:** Sequential linear chain (Summarizer → Classifier → Emoji → Reasoner → Evaluator).

**Tradeoff:** Each agent depends on the prior agent's output, so parallelism would not reduce latency in this specific pipeline. However, sequential execution means total latency is the **sum** of all LLM calls (5 calls per pass, up to 3 retries = worst case 20 calls). In a production system with strict latency budgets, you could restructure Agents 3 and 4 to run in parallel (both only need emotion + summary) to save one round trip.

### 2. LangGraph StateGraph vs. Simple Function Chaining

**Chosen:** LangGraph `StateGraph` with compiled graph and conditional edges.

**Tradeoff:** LangGraph adds a dependency and abstraction layer, but provides built-in support for conditional branching (retry loop), state persistence, observability hooks, and future extensibility (streaming, checkpointing, human-in-the-loop). For a 5-node linear graph the overhead is minimal; the benefit grows as the pipeline evolves.

### 3. TypedDict Graph State vs. Pydantic Model State

**Chosen:** `TypedDict` for the LangGraph state schema; separate `Pydantic` models for API request/response validation.

**Tradeoff:** LangGraph's `StateGraph` works most naturally with `TypedDict`. Using Pydantic directly as graph state is possible but introduces serialisation friction. Keeping both means mild duplication between `EmotionGraphState` and `EmotionState`, but gives the API layer strict input/output validation without coupling it to the graph's internal representation.

### 4. Single OpenAI Model for All Agents

**Chosen:** Every agent uses the same model (`gpt-4o-mini`) with the same temperature.

**Tradeoff:** In production you may want per-agent model tuning. The Summarizer benefits from a more creative temperature, while the Classifier benefits from near-zero temperature for deterministic labels. A single-model approach keeps configuration simple but sacrifices per-agent optimisation. The `config.py` can be extended to per-agent model/temp settings.

### 5. Accuracy Self-Assessment (LLM as Judge)

**Chosen:** Agent 4 (Reasoner) assigns its own `accuracy_score`; Agent 5 (Evaluator) gates on it.

**Tradeoff:** LLM self-evaluation is notoriously uncalibrated — a model may consistently rate itself 80%+ regardless of actual quality. A more robust approach would use a separate fine-tuned evaluation model, human-in-the-loop feedback, or ground-truth labels. The current approach is pragmatic for an MVP but should not be relied on for critical decisions.

### 6. Retry Strategy — Full Pipeline Re-run

**Chosen:** On failure the graph loops back to Agent 1 (Summarizer), re-running the entire chain.

**Tradeoff:** Re-running from scratch gives the pipeline a fresh chance, but costs 5 additional LLM calls per retry. An alternative is to retry only from the failing agent (e.g., re-run the Reasoner with a different prompt). Full re-run was chosen for simplicity and because a bad summary often cascades into a bad classification.

### 7. Frontend SSR vs. Client Components

**Chosen:** Client-side form with `"use client"` components; no SSR for the analysis flow.

**Tradeoff:** The analysis call is user-initiated and non-cacheable, so SSR provides no SEO or performance benefit. Client components allow real-time loading states and error handling. Static metadata (title, description) is still rendered server-side via the layout.

### 8. No Authentication / Rate Limiting

**Chosen:** Open API with CORS restricted to `localhost:3000`.

**Tradeoff:** Acceptable for local development / interview demo. Production deployment must add API key authentication, per-IP rate limiting, and input sanitisation to prevent prompt injection and cost abuse.

---

## Future Improvements

- **Streaming responses** — Use LangGraph's `astream_events` + SSE to stream agent progress to the UI in real time.
- **Checkpointing** — Persist graph state to a database so interrupted runs can resume.
- **Observability** — Integrate LangSmith or OpenTelemetry for distributed tracing across agents.
- **Caching** — Cache summaries/emotions for repeated inputs to reduce LLM spend.
- **Testing** — Add pytest for backend agents and Playwright/Cypress for frontend E2E.

---

## License

MIT

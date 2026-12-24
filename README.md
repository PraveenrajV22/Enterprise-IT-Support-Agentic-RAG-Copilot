# Enterprise IT Support Agentic RAG Copilot

An end-to-end **Forward Deployed Engineer (FDE) project** that turns a notebook-style Agentic RAG workflow into a deployable internal product using **LangGraph, FastAPI, Pinecone, Groq, Tavily, HTML, CSS, and JavaScript**.

---

## 1. Business Problem

### Customer
**Rajali**, a fictional 3,000-employee retail company.

### Problem
The internal IT team maintains many documents: VPN instructions, password rules, MFA policies, software installation rules, laptop troubleshooting guides, and service-desk runbooks.

Employees still create repetitive support tickets because:
- They do not know where the correct document is.
- Traditional keyword search returns too many results.
- A normal chatbot may hallucinate an answer.
- Internal documents can be incomplete or outdated.
- Some questions require current vendor information from the public web.

### Example
An employee asks:
> **“How do I connect to the company VPN from home?”**

The answer exists in the private company KB, so the system should **not search the public internet**.

Another employee asks:
> **“What is the latest Microsoft Teams outage guidance?”**

The internal KB may not contain current outage information. The system should recognize weak private evidence, use external search, grade that evidence, and answer with an external-source note.

### Business Goal
Build a secure IT Support Copilot that:
1. Searches trusted private knowledge first.
2. Checks whether retrieved evidence is good enough.
3. Uses web search only when private knowledge is insufficient.
4. Rewrites weak queries and retries.
5. Generates grounded answers.
6. Shows the decision path for transparency and debugging.
7. Lets authorised staff add new company documents.

---

## 2. Why This Is an FDE Project

A Forward Deployed Engineer does more than build an LLM notebook. The FDE turns the customer's problem into a usable product.

Customer Problem → Discovery & Requirements → Solution Architecture → Data / Knowledge Integration → Agentic RAG Development → API Development → User Interface → Security + Audit + Testing → Deployment → Observe + Improve

This repository demonstrates each layer.

---

## 3. High-Level Architecture

Employee / User → HTML/CSS/JavaScript Web UI (`POST /api/chat`) → FastAPI → LangGraph (Agentic RAG Control) → Private KB (Pinecone) / Tavily Web Search → Groq LLM (Grounded Answer)

---

## 4. Agentic RAG Workflow

Question
→ [1] Route Question
  - Greeting / simple chat → Direct Answer
  - IT support question → [2] Retrieve from Private Pinecone KB
    → [3] Grade Private Evidence
      - GOOD → Generate from KB
      - WEAK → [4] Tavily Web Search
        → [5] Grade Web Evidence
          - GOOD → Generate Web Answer
          - WEAK → [6] Rewrite Query → Retry Private KB → Max retry reached? → Insufficient Evidence

### Why Agentic?

Standard RAG follows a fixed path: `Question → Retrieve → Generate`.

Agentic RAG makes runtime decisions based on state: `Question → Route → Retrieve → Evaluate evidence → Choose KB or Web → Rewrite if needed → Retry (with guard) → Generate grounded answer`.

---

## 5. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Agent Workflow | LangGraph | Stateful routing and conditional decisions |
| LLM | Groq (`openai/gpt-oss-20b`) | Routing, grading, rewriting, and answer generation |
| Embeddings | HuggingFace `all-MiniLM-L6-v2` | Local 384-dimensional embeddings |
| Vector DB | Pinecone | Private enterprise knowledge base |
| External Search | Tavily | Fallback when company KB is insufficient |
| API | FastAPI | Backend and REST endpoints |
| Frontend | HTML/CSS/JavaScript | Employee-facing interface |
| Audit | SQLite | Basic decision-path logging |
| Packaging | Docker | Reproducible deployment |

---

## 6. Project Structure

- `app/api/routes.py` — Chat, health, and ingestion APIs
- `app/core/config.py` — Environment configuration
- `app/core/logging.py` — Logging configuration
- `app/rag/state.py` — LangGraph state + structured decisions
- `app/rag/vectorstore.py` — Pinecone + embeddings
- `app/rag/workflow.py` — Complete Agentic RAG graph
- `app/services/audit.py` — SQLite query audit
- `app/services/ingestion.py` — PDF/TXT/MD/DOCX loading + chunking
- `app/main.py` — FastAPI application
- `data/sample_kb/` — `company_it_handbook.md`, `service_desk_runbook.md`
- `static/` — `css/style.css`, `js/app.js`
- `templates/index.html`
- `tests/test_ingestion.py`
- `uploads/`, `.env.example`, `.gitignore`, `Dockerfile`, `ingest_sample_kb.py`, `requirements.txt`, `run.py`, `README.md`

---

## 7. Quick Start

### Step 1 — Clone the repository
`git clone https://github.com/<your-username>/Enterprise-IT-Support-Agentic-RAG-Copilot.git`
`cd Enterprise-IT-Support-Agentic-RAG-Copilot`

### Step 2 — Create and activate a virtual environment
`python -m venv .venv`
- Windows (PowerShell): `.venv\Scripts\Activate.ps1`
- macOS / Linux: `source .venv/bin/activate`

### Step 3 — Install dependencies
`pip install -r requirements.txt`

### Step 4 — Configure environment variables
Create a `.env` file in the project root (or copy from `.env.example`):

- `GROQ_API_KEY=your_groq_api_key_here`
- `TAVILY_API_KEY=your_tavily_api_key_here`
- `PINECONE_API_KEY=your_pinecone_api_key_here`
- `PINECONE_INDEX_NAME=industry-ai-support-rag`
- `PINECONE_NAMESPACE=langgraph-agentic-rag`
- `GROQ_MODEL=openai/gpt-oss-20b`
- `EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2`
- `ADMIN_API_KEY=change-me-in-production`
- `APP_ENV=development`

| Variable | Description | Required |
|---|---|---|
| `GROQ_API_KEY` | API key for Groq LLM | Yes |
| `TAVILY_API_KEY` | API key for Tavily web search | Yes |
| `PINECONE_API_KEY` | API key for Pinecone vector database | Yes |
| `PINECONE_INDEX_NAME` | Pinecone index name | Optional |
| `PINECONE_NAMESPACE` | Pinecone namespace for document isolation | Optional |
| `GROQ_MODEL` | Groq model identifier | Optional |
| `EMBEDDING_MODEL` | Local HuggingFace embedding model identifier | Optional |
| `ADMIN_API_KEY` | Secret key for `/api/ingest` admin endpoint | Optional |
| `APP_ENV` | `development` or `production` | Optional |

> **Security Note:** Never commit `.env` to version control. Always keep it listed in `.gitignore` and use a strong random value for `ADMIN_API_KEY` in production.

### Step 5 — Load sample company knowledge
`python ingest_sample_kb.py`

### Step 6 — Run the application
`python run.py`
- Web UI: `http://127.0.0.1:8000`
- Interactive API Docs: `http://127.0.0.1:8000/docs`

---

## 8. Demo Scenarios

| Scenario | Sample Question | Expected Decision Path |
|---|---|---|
| **Private KB Success** | *How do I connect to the company VPN from home?* | `Router → KB → Retrieve → KB Grade: GOOD → Private KB Answer` |
| **Company Policy** | *Can IT support ask me to share my MFA code?* | `Router → KB → Retrieve → KB Grade: GOOD → Private KB Answer` |
| **External / Current Info** | *What is the latest Microsoft Teams outage guidance?* | `Router → KB → KB Grade: WEAK → Tavily Search → Web Grade: GOOD → Web Answer` |
| **Query Rewrite** | *My work communication app is acting strange after the new update.* | `Router → KB → WEAK → Tavily → WEAK → Rewrite Query → Retry` |
| **Direct Chat** | *Hello!* | `Router → DIRECT → Direct Answer` |

---

## 9. Document Upload & Ingestion

Authorized admins can upload new internal documents via the sidebar (**Add Company Document**) using the `ADMIN_API_KEY` from `.env`.

Supported formats: `.pdf`, `.txt`, `.md`, `.docx`

Pipeline: `Upload → Validate Type → Load Text → Recursive Chunking → Embeddings → Pinecone Indexing`

Uploaded documents are immediately available for retrieval without editing any code.

---

## 10. API Endpoints

- **`GET /api/health`**: Health check endpoint.
- **`POST /api/chat`**: Accepts `{"question": "How do I reset my company password?"}` and returns `answer`, `source_used` (`private_kb`), `trace`, and `citations`.
- **`POST /api/ingest`**: Protected by the `X-Admin-Key` header. Uploads a document and indexes its chunks into Pinecone.

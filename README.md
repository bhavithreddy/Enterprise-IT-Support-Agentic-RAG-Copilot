<div align="center">

# 🛡️ Enterprise IT Support Agentic RAG Copilot

**An end-to-end Forward Deployed Engineer (FDE) project that turns a notebook-style Agentic RAG workflow into a deployable internal product.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic%20Workflow-1C3C3C)
![Pinecone](https://img.shields.io/badge/Pinecone-Vector%20DB-000000)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![Status](https://img.shields.io/badge/Status-Working%20Demo-success)

</div>

---

## 📑 Table of Contents

1. [Business Problem](#1-business-problem)
2. [Why This Is an FDE Project](#2-why-this-is-an-fde-project)
3. [Key Features](#3-key-features)
4. [Architecture](#4-architecture)
5. [Agentic RAG Workflow](#5-agentic-rag-workflow)
6. [Technology Stack](#6-technology-stack)
7. [Project Structure](#7-project-structure)
8. [Setup and Installation](#8-setup-and-installation)
9. [Environment Variables](#9-environment-variables)
10. [Load the Sample Knowledge Base](#10-load-the-sample-knowledge-base)
11. [Run the Application](#11-run-the-application)
12. [Demo Scenarios](#12-demo-scenarios)
13. [Document Upload (Admin)](#13-document-upload-admin)
14. [API Reference](#14-api-reference)
15. [Docker](#15-docker)
16. [Security Considerations](#16-security-considerations)
17. [Troubleshooting](#17-troubleshooting)
18. [Design Decisions and Trade-offs](#18-design-decisions-and-trade-offs)
19. [Roadmap](#19-roadmap)
20. [Credits and Learning Reference](#20-credits-and-learning-reference)
21. [Author](#21-author)

---

## 1. Business Problem

### Customer
**NovaRetail**, a fictional 3,000-employee retail company.

### Problem
The IT team maintains many documents: VPN instructions, password rules, MFA policy, software installation rules, laptop troubleshooting guides, and service-desk runbooks.

Employees still raise repetitive tickets because:

- They do not know which document has the answer.
- Keyword search returns too many irrelevant results.
- A plain chatbot can **hallucinate** an answer.
- Internal documents can be incomplete or outdated.
- Some questions need **current vendor information** from the public web.

### Example

| Employee asks | Where the answer lives | Correct behavior |
|---|---|---|
| "How do I connect to the company VPN from home?" | Private company KB | Answer from the KB. **Do not** call the public web. |
| "Can IT support ask me to share my MFA code?" | Private company KB | Answer from the KB with the policy. |
| "What is the latest Microsoft Teams outage guidance?" | Not in the KB | Detect weak private evidence, search the web, grade it, answer with an **external-source warning**. |
| "Hello!" | Nowhere | Reply directly. No retrieval needed. |

### Business Goal
Build a secure IT Support Copilot that:

1. Searches **trusted private knowledge first**.
2. **Checks whether the retrieved evidence is good enough**.
3. Uses web search **only when private knowledge is insufficient**.
4. **Rewrites weak queries** and retries.
5. Generates **grounded answers**.
6. Shows the **decision path** for transparency and debugging.
7. Lets authorized staff **add new documents** without touching code.

---

## 2. Why This Is an FDE Project

A Forward Deployed Engineer does more than build an LLM notebook. The job is to turn a customer's problem into a usable product.

```
Customer Problem
      ↓
Discovery and Requirements
      ↓
Solution Architecture
      ↓
Data / Knowledge Integration
      ↓
Agentic RAG Development
      ↓
API Development
      ↓
User Interface
      ↓
Security + Audit + Testing
      ↓
Deployment
      ↓
Observe + Improve
```

This repository demonstrates each layer.

---

## 3. Key Features

| Feature | Description |
|---|---|
| 🧭 **Intelligent routing** | Greetings go straight to the LLM; IT questions go through retrieval. |
| 📚 **Private-KB-first retrieval** | Searches the company vector store before anything else. |
| ⚖️ **Evidence grading** | An LLM grader judges whether retrieved chunks actually answer the question. |
| 🌐 **Web fallback** | Searches the public web only when the KB is weak, and grades that evidence too. |
| ✍️ **Query rewriting** | Weak queries are rewritten and retried, with a **retry guard** to prevent infinite loops. |
| 🔍 **Transparent trace** | Every response returns the full decision path (`Router → KB → Grade → ...`). |
| 📤 **Live document ingestion** | Admins upload PDF/TXT/MD/DOCX and it is searchable immediately. |
| 🔐 **Protected admin endpoint** | Ingestion requires an `X-Admin-Key` header. |
| 🧾 **Audit logging** | Queries and decision paths are stored in SQLite. |
| 🐳 **Dockerized** | Reproducible deployment with a single image. |

---

## 4. Architecture

```
                   ┌─────────────────────┐
                   │   Employee / User   │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │ HTML / CSS / JS UI  │
                   └──────────┬──────────┘
                              │  POST /api/chat
                              ▼
                   ┌─────────────────────┐
                   │       FastAPI       │
                   └──────────┬──────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │      LangGraph      │
                   │ Agentic RAG Control │
                   └──────────┬──────────┘
                              │
               ┌──────────────┴──────────────┐
               ▼                             ▼
       ┌───────────────┐              ┌──────────────┐
       │  Private KB   │              │ Tavily Web   │
       │   Pinecone    │              │   Search     │
       └───────┬───────┘              └──────┬───────┘
               │                             │
               └──────────────┬──────────────┘
                              ▼
                     ┌────────────────┐
                     │      LLM       │
                     │ Grounded Answer│
                     └────────────────┘
```

**Request lifecycle**

1. The browser sends the question to `POST /api/chat`.
2. FastAPI invokes the compiled LangGraph workflow.
3. The graph routes, retrieves, grades, and optionally searches the web or rewrites the query.
4. The LLM generates an answer using only the selected evidence.
5. The API returns the answer, source type, citations, and the decision trace.
6. The query and trace are written to the SQLite audit log.

---

## 5. Agentic RAG Workflow

```
Question
   ↓
[1] Route Question
   ├── Greeting / simple chat ─────────────→ Direct Answer
   │
   └── IT support question
                ↓
[2] Retrieve from Private KB (Pinecone)
                ↓
[3] Grade Private Evidence
       ┌────────┴────────┐
       │                 │
     GOOD               WEAK
       │                 │
       ▼                 ▼
Generate from KB    [4] Tavily Web Search
                         ↓
                  [5] Grade Web Evidence
                    ┌────┴─────┐
                    │          │
                  GOOD        WEAK
                    │          │
                    ▼          ▼
            Generate from   [6] Rewrite Query
               Web              ↓
                          Retry Private KB
                                ↓
                       Max retries reached?
                                ↓
                     Insufficient Evidence
```

### Why "Agentic"?

**Normal RAG**

```
Question → Retrieve → Generate
```

**This project**

```
Question → Route → Retrieve → Evaluate evidence → Choose KB or Web
        → Rewrite if needed → Retry → Generate grounded answer
```

The system **decides what to do next based on its current state**, instead of blindly answering from whatever vectors came back.

### Graph nodes

| Node | Responsibility |
|---|---|
| `route_question` | Classifies the message as DIRECT or KB-needed |
| `retrieve_kb` | Similarity search against the private vector index |
| `grade_kb` | Structured GOOD / WEAK decision on KB chunks |
| `web_search` | External search when private evidence is weak |
| `grade_web` | Structured GOOD / WEAK decision on web results |
| `rewrite_query` | Produces a better query and increments the retry counter |
| `generate_kb` / `generate_web` / `generate_direct` | Final answer generation per source |
| `insufficient_evidence` | Honest "I could not find a reliable answer" exit |

---

## 6. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Agent workflow | **LangGraph** | Stateful routing and conditional decisions |
| LLM | **OpenRouter (free models)** | Routing, grading, rewriting, answer generation |
| Embeddings | **HuggingFace `all-MiniLM-L6-v2`** | Local 384-dimension embeddings |
| Vector DB | **Pinecone** | Private enterprise knowledge base |
| External search | **Tavily** | Fallback when the company KB is insufficient |
| API | **FastAPI + Uvicorn** | Backend and REST endpoints |
| Frontend | **HTML / CSS / JavaScript** | Employee-facing chat interface |
| Audit | **SQLite** | Decision-path logging |
| Packaging | **Docker** | Reproducible deployment |

---

## 7. Project Structure

```
Enterprise-IT-Support-Agentic-RAG-Copilot/
│
├── RAG/                        # Agentic RAG core (state, vector store, workflow)
├── app/                        # FastAPI application (routes, config, services)
├── data/                       # Sample company knowledge base documents
├── static/                     # CSS and JavaScript for the web UI
├── templates/                  # HTML templates (index.html)
├── uploads/                    # Uploaded documents (ignored by git)
│
├── create_project.py           # Scaffolding script that generates the project files
├── ingest_sample_kb.py         # Loads the sample KB into Pinecone
├── run.py                      # Starts the FastAPI server
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container image definition
├── .dockerignore
├── .gitignore
└── README.md
```

---

## 8. Setup and Installation

### Prerequisites

- Python **3.10+**
- A [Pinecone](https://www.pinecone.io/) account and API key
- A [Tavily](https://tavily.com/) API key
- An [OpenRouter](https://openrouter.ai/) API key
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/bhavithreddy/Enterprise-IT-Support-Agentic-RAG-Copilot.git
cd Enterprise-IT-Support-Agentic-RAG-Copilot
```

### Step 2: Create a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv venv
venv\Scripts\Activate
```

**macOS / Linux**

```bash
python -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

> 💡 Using `python -m pip` instead of `pip` works even on locked-down Windows machines where `pip.exe` is blocked by Application Control policies.

### Step 4: Configure environment variables

Create a `.env` file in the project root (see the next section).

---

## 9. Environment Variables

Create `.env` in the project root:

```env
# LLM (OpenRouter)
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=your_free_model_id_here

# External web search
TAVILY_API_KEY=your_tavily_api_key_here

# Vector database
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=fde-it-support-rag
PINECONE_NAMESPACE=company-it-kb

# Embeddings (local HuggingFace model, no API key needed)
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Security
ADMIN_API_KEY=change-me-in-production

# App
APP_ENV=development
```

| Variable | Purpose | Required |
|---|---|---|
| `OPENROUTER_API_KEY` | LLM access for routing, grading, rewriting, generation | ✅ |
| `OPENROUTER_MODEL` | Model identifier used for all LLM calls | ✅ |
| `TAVILY_API_KEY` | Web search fallback | ✅ |
| `PINECONE_API_KEY` | Vector database access | ✅ |
| `PINECONE_INDEX_NAME` | Index name (384 dimensions, cosine) | Optional |
| `PINECONE_NAMESPACE` | Namespace for isolating company documents | Optional |
| `EMBEDDING_MODEL` | HuggingFace embedding model | Optional |
| `ADMIN_API_KEY` | Protects the document ingestion endpoint | ✅ for ingestion |
| `APP_ENV` | `development` or `production` | Optional |

### ⚠️ Security notes

- **Never commit `.env`.** It is already listed in `.gitignore`.
- Replace `ADMIN_API_KEY` with a long random value outside local development.
- Rotate any key that was ever pushed to a public repository.
- Give each key only the permissions it needs.

---

## 10. Load the Sample Knowledge Base

```bash
python ingest_sample_kb.py
```

This runs the ingestion pipeline:

```
Company Documents (data/)
        ↓
   Load Documents
        ↓
 Recursive Chunking
        ↓
HuggingFace Embeddings (384-dim)
        ↓
   Pinecone Index
```

Run this **once** before starting the app. Re-running it is safe if you use a fixed namespace, but check for duplicate chunks.

---

## 11. Run the Application

```bash
python run.py
```

| URL | Purpose |
|---|---|
| http://127.0.0.1:8000 | Chat UI |
| http://127.0.0.1:8000/docs | Interactive Swagger API docs |
| http://127.0.0.1:8000/api/health | Health check |

---

## 12. Demo Scenarios

Each scenario shows a different branch of the graph. Check the **trace** panel in the UI to see the path.

### Demo A: Private KB success

**Ask:** `How do I connect to the company VPN from home?`

```
Router → KB
Private KB Retrieval
KB Grade → GOOD
Answer Generation → PRIVATE KB
```

**Takeaway:** trusted internal knowledge is preferred. No public web call is made.

### Demo B: Company policy question

**Ask:** `Can IT support ask me to share my MFA code?`

```
Router → KB
Private KB Retrieval
KB Grade → GOOD
Answer Generation → PRIVATE KB
```

**Takeaway:** RAG lets the model answer with company-specific policy it was never trained on.

### Demo C: Current / external information

**Ask:** `What is the latest Microsoft Teams outage guidance?`

```
Router → KB
Private KB Retrieval
KB Grade → WEAK
Tavily Web Search
Web Grade → GOOD
Answer Generation → WEB (with external-source warning)
```

**Takeaway:** the agent picks another source instead of answering from irrelevant vectors.

### Demo D: Query rewrite and retry

**Ask:** `My work communication app is acting strange after the new update. What should I do?`

```
Router → KB
KB Grade → WEAK
Web Grade → WEAK
Rewrite Query
Retry Private KB
...
```

**Takeaway:** retrieval failure is not the end. The agent improves the query and retries, with a retry cap to avoid loops.

### Demo E: Direct conversation

**Ask:** `Hello!`

```
Router → DIRECT
Direct Answer
```

**Takeaway:** not every message should trigger expensive vector or web search.

---

## 13. Document Upload (Admin)

The sidebar has an **Add Company Document** panel. Enter your `ADMIN_API_KEY` and upload a file.

**Supported formats:** `.pdf`, `.txt`, `.md`, `.docx`

```
Upload
  ↓
Validate File Type
  ↓
Load Text
  ↓
Recursive Chunking
  ↓
Embeddings
  ↓
Pinecone Indexing
  ↓
Immediately Searchable
```

This matters in a customer deployment: when a new policy is published, nobody has to edit Python.

---

## 14. API Reference

### `GET /api/health`

Health check.

```bash
curl http://127.0.0.1:8000/api/health
```

### `POST /api/chat`

**Request**

```json
{ "question": "How do I reset my company password?" }
```

**Example**

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I reset my company password?"}'
```

**Response**

```json
{
  "answer": "...",
  "source_used": "private_kb",
  "trace": [
    "Router → KB",
    "Private KB retrieval → 4 chunks",
    "KB evidence grade → GOOD",
    "Answer generation → PRIVATE KB"
  ],
  "citations": []
}
```

| Field | Meaning |
|---|---|
| `answer` | Final grounded answer |
| `source_used` | `private_kb`, `web`, `direct`, or `insufficient` |
| `trace` | Ordered decision path |
| `citations` | Source documents or URLs used |

### `POST /api/ingest`

Protected by the `X-Admin-Key` header. Uploads a document and indexes its chunks in Pinecone.

```bash
curl -X POST http://127.0.0.1:8000/api/ingest \
  -H "X-Admin-Key: your_admin_key" \
  -F "file=@./data/new_policy.pdf"
```

| Status | Meaning |
|---|---|
| `200` | Document ingested |
| `400` | Unsupported or empty file |
| `401/403` | Missing or wrong admin key |

---

## 15. Docker

```bash
docker build -t it-support-copilot .
docker run -p 8000:8000 --env-file .env it-support-copilot
```

Open http://localhost:8000.

> Pass secrets with `--env-file` or your orchestrator's secret store. Never bake `.env` into the image (`.dockerignore` excludes it).

---

## 16. Security Considerations

| Concern | Mitigation |
|---|---|
| Secret leakage | `.env` in `.gitignore` and `.dockerignore` |
| Unauthorized ingestion | `X-Admin-Key` header on `/api/ingest` |
| Malicious uploads | File-type validation before parsing |
| Hallucination | Evidence grading plus an "insufficient evidence" exit |
| Untrusted web content | Web answers carry an explicit external-source warning |
| Auditability | Every query and decision path stored in SQLite |
| Prompt injection from documents | Documents are treated as data, not instructions (see Roadmap for stronger controls) |

**Production hardening still needed:** per-user authentication (SSO/OIDC), rate limiting, per-department document access control, PII redaction, and HTTPS termination.

---

## 17. Troubleshooting

| Problem | Fix |
|---|---|
| `pip.exe` blocked on Windows | Use `python -m pip install -r requirements.txt` |
| `venv\Scripts\Activate` is blocked in PowerShell | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again |
| Pinecone dimension mismatch | Create the index with **384** dimensions for `all-MiniLM-L6-v2` |
| Empty answers or `WEAK` every time | Run `python ingest_sample_kb.py` and confirm the namespace matches `.env` |
| `401` from the LLM | Check `OPENROUTER_API_KEY` and that the model ID exists |
| Rate limit errors on free models | Wait and retry, or switch to another free model |
| Upload returns 401/403 | `X-Admin-Key` must match `ADMIN_API_KEY` exactly |
| Slow first request | The embedding model downloads on first use |

---

## 18. Design Decisions and Trade-offs

- **Private KB before the web.** Company policy is authoritative; web results are supplementary and clearly labeled.
- **LLM-as-grader.** More flexible than a fixed similarity threshold, but costs an extra call and can be inconsistent.
- **Local embeddings.** No per-token embedding cost and no data leaves the machine for vectorization.
- **Retry guard.** Caps the rewrite loop so a bad query cannot cause infinite cycles or runaway cost.
- **SQLite audit log.** Simple for a demo; swap for Postgres plus a log pipeline in production.
- **Free LLM tier.** Great for development; expect rate limits and variable quality for grading steps.

---
<img width="1742" height="927" alt="image" src="https://github.com/user-attachments/assets/b47e4cec-5658-4856-8023-a68bc0a18cd7" />





**Yelti Bhavith Reddy**
DevOps / DevSecOps Engineer

[![GitHub](https://img.shields.io/badge/GitHub-bhavithreddy-181717?logo=github)](https://github.com/bhavithreddy)

⭐ If this project helped you, consider starring the repo.

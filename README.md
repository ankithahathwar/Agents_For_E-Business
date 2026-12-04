# Agent Boutique — Bespoke AI Atelier

A full-stack AI-driven luxury fashion storefront and bespoke customization engine. The platform pairs a bar-free **React (Vite)** editorial storefront (**Maison** layout with **Noir** and **Bright** themes, **Proza Libre SemiBold** typography, and custom category studio portraits) with a **FastAPI** backend backed by **Neon PostgreSQL (`pgvector`)** and **Groq** tool-calling inference to power **Marco**, a personal bespoke stylist.

---

## Key Engineering Features

### 1. Native LLM Tool-Calling Concierge (`search_catalog`)
Rather than relying on brittle Python keyword slot-extractors or an isolated pre-classifier, Marco uses native OpenAI-compatible **tool calling** via Groq:
* **`search_catalog(category, query)`:** Queries the 173-item catalog across 9 dress rooms (`Gowns`, `Sarees`, `Suits - Men`, `Suits - Women`, `Coats - Men`, `Coats - Women`, `Scarfs - Men`, `Scarfs - Women`, `Bespoke Fabrics`).
* **Resilient Hybrid Retrieval:** Attempts semantic vector search using **Gemini Embeddings (`gemini-embedding-2`)** + `pgvector`, and automatically falls back to **PostgreSQL SQL (`category` / `ILIKE`)** if embeddings are geo-blocked or unavailable.
* **Session Context:** `SESSION_MEMORY` retains up to the last 20 messages per `session_id` in server memory.

### 2. Multi-Model Fallback & Rate-Limit Protection
* **Output Cap:** Sets `max_tokens=700` to stay within Groq's free-tier output-tokens-per-minute (OTPM) limits.
* **Automatic Model Switching:** If the primary model hits `429` (`rate_limit_exceeded`), `tool_use_failed`, `model_not_found`, or overload, `handle_concierge_chat` automatically advances through `["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"]` while passing the full `SESSION_MEMORY` conversation history.

### 3. Strict Scope Guardrail & Mid-Flow Anchoring
* Controlled via `MARCO_SYSTEM_PROMPT`: politely refuses off-topic requests (politics, math, coding, general trivia) while keeping the customer anchored to their current garment, fabric, or lining step instead of resetting the conversation.
* Answers sensory tailoring, drape, and craftsmanship questions about catalog garments and fabrics on-topic.

### 4. Bar-Free Maison UI & Smart Link Router
* **Editorial Storefront (`frontend-ui/`):** Borderless floating navigation with **Noir** and **Bright** themes, auto-hiding header on scroll, slow `.reveal-up` scroll animations, multi-view navigation (`Atelier`, `Lookbook`, `Fabrics`, `Craft`), and custom studio portraits in `public/collections/`.
* **Animated Stylist (`MarcoCharacter`):** Custom couture hanger character with a dancing invite animation when closed, a thinking pose when replying, and a floating right-side chat panel.
* **Preview vs. Selection Routing:** View-only `/shop/<id>` links let users preview garments on the left without advancing the chat; explicit `/choose/<id>`, `/fabric/<slug>`, `/lining/<slug>`, `/add-to-bag/<id>`, and `/bag` links apply selections and add configured cuts directly to the Bag drawer.

### 5. Relational Order Persistence Archive
* `POST /api/orders` serializes configured apparel cuts and meter-length bespoke fabric orders into the PostgreSQL `orders` table and returns a confirmation reference (`#ORDER-00<id>`).

---

## Technology Stack

### Frontend (`frontend-ui/`)
* **Framework:** React 19 (Vite)
* **Styling:** Vanilla CSS3 (`Proza Libre` SemiBold, CSS custom properties for Noir & Bright themes)
* **Assets:** Custom generated studio portraits in `frontend-ui/public/collections/`

### Backend (`main.py`)
* **Framework:** FastAPI + Uvicorn (Python 3.10+)
* **Database:** Neon PostgreSQL with `pgvector` (`psycopg2` + `RealDictCursor`)
* **Embeddings:** Google GenAI SDK (`gemini-embedding-2`) with PostgreSQL SQL fallback
* **LLM Inference:** Groq Cloud (`qwen/qwen3.8-27b`, `openai/gpt-oss-20b`, `openai/gpt-oss-120b`)

---

## Database Schema Blueprints

### `products`
```sql
CREATE TABLE products (
    base_product_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    customization_matrix JSONB NOT NULL,
    image_url TEXT
);
```

### `catalog_embeddings`
```sql
CREATE TABLE catalog_embeddings (
    id SERIAL PRIMARY KEY,
    base_product_id VARCHAR(50) REFERENCES products(base_product_id),
    embedding vector(3072)
);
```

### `orders`
Auto-verified on FastAPI startup:
```sql
CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    session_id VARCHAR(50) NOT NULL,
    items_payload TEXT NOT NULL,
    order_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Offline RAG Evaluation (`evaluate_rag.py`)
`evaluate_rag.py` is a standalone offline benchmark suite (not imported by `main.py` at runtime) that evaluates retrieval, groundedness, answer relevancy, clarification, and firewall refusal across a 22-case golden dataset against the live `/api/chat` endpoint.

### Latest Live Evaluation Results (`173` products)
- **Total Tests Run:** `22` (`13` retrieval | `3` clarification | `6` firewall)
- **Comprehensive System Accuracy:** **`86.36%`** (`19/22` passed)
- **Avg Groundedness Score:** **`1.00 / 1.0`** (Faithfulness — no hallucinations)
- **Avg Answer Relevancy:** **`1.00 / 1.0`**
- **Avg Clarification Score:** **`1.00 / 1.0`** (`3/3` asked Men's vs. Women's)

---

## Local Workspace Setup

### Prerequisites
* Node.js (v18+) & npm
* Python (v3.10+)
* A PostgreSQL / Neon connection string with `pgvector` enabled

### 1. Backend Setup
```powershell
cd Agents_For_E-Business
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `.env` in `Agents_For_E-Business/`:
```text
DATABASE_URL="postgresql://user:password@endpoint-pool.neon.tech/neondb?sslmode=require"
GROQ_API_KEY="gsk_your_groq_api_key"
GEMINI_API_KEY="AIzaSy_your_gemini_api_key"
```

Run the backend:
```powershell
.\venv\Scripts\uvicorn.exe main:app --reload
```
The API listens at `http://127.0.0.1:8000`.

### 2. Frontend Setup
In a second terminal:
```powershell
cd Agents_For_E-Business\frontend-ui
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## Cloud Deployment (Vercel & Render)

* **Backend (Render):** Connect the GitHub repository (`main` branch) using `backend.Dockerfile`, and set `DATABASE_URL`, `GROQ_API_KEY`, and `GEMINI_API_KEY` in Render Environment Variables.
* **Frontend (Vercel):** Import `Agents_For_E-Business/frontend-ui` on Vercel and set `VITE_API_URL` to your live Render backend URL (no trailing slash).

---

## Docker Deployment (Local / Self-Hosted)

```bash
docker-compose up --build -d
```
- Backend: `http://127.0.0.1:8000`
- Frontend: `http://localhost:5173`

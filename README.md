# 🔬 Multi-Agent AI Research Assistant

> A production-grade AI research platform powered by **OpenAI**, **Olostep**, **Reflex**, and a hierarchical multi-agent architecture. Think Perplexity + Deep Research + Manus AI — built with Python 3.12.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 **6 Specialized AI Agents** | Manager, Planner, Judge, Analyst, Summarizer, Citation |
| 🌐 **Live Web Intelligence** | Real-time search + scrape via all 4 Olostep APIs |
| ⚖️ **Evidence Quality Scoring** | Judge agent scores 0.0–1.0; deep research loops if below 0.85 |
| 📄 **PDF + Markdown Export** | Professional styled reports with citations |
| 📡 **Live Workflow Logs** | Real-time agent activity streaming in the UI |
| 🎨 **Modern Dark UI** | Glassmorphism, gradients, micro-animations via Reflex |
| 🗄️ **Persistent Storage** | SQLite (local) / PostgreSQL (prod) via SQLAlchemy |
| 🐳 **Docker-Ready** | Full Docker + docker-compose deployment support |

---

## 🏗️ Architecture

```
User Query
    │
    ▼
Manager Agent ──── orchestrates all agents
    │
    ├─► Planner Agent    →  Research plan + search queries
    ├─► Answer API       →  Quick initial evidence via Olostep
    ├─► Judge Agent      →  Score evidence (0.0–1.0)
    │       │
    │       ├─ Score ≥ 0.85 → Analyst Agent → Report
    │       └─ Score < 0.85 → Deep Research Loop
    │                           │
    │                     Search+Scrape API
    │                     Summarizer Agent
    │                     Judge Agent (re-evaluate)
    │                           │
    ├─► Analyst Agent    →  Generates markdown report
    └─► Citation Agent   →  Validates and formats references
              │
              ▼
     Final Report (Markdown + PDF)
```

---

## 📂 Project Structure

```
multi_agent_research_assistant/
├── app/
│   ├── agents/          # 6 specialized AI agents
│   ├── tools/           # Olostep API tool wrappers
│   ├── workflows/       # Research pipeline, orchestrator, evaluator
│   ├── ui/              # Reflex frontend (pages, components, state)
│   ├── schemas/         # Pydantic structured output schemas
│   ├── services/        # OpenAI, Olostep, tracing, storage services
│   ├── utils/           # Logging, formatting, prompts, markdown
│   ├── exports/         # PDF and Markdown output files
│   ├── config.py        # Environment configuration
│   ├── constants.py     # App-wide constants
│   └── main.py          # Reflex app entry point
├── tests/               # pytest unit + integration tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
├── rxconfig.py
└── .env.example
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/yourorg/research-assistant.git
cd multi_agent_research_assistant

# Create virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys:
```

```env
OPENAI_API_KEY=sk-...
OLOSTEP_API_KEY=...
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./research.db
ENVIRONMENT=development
```

**Get your API keys:**
- OpenAI: https://platform.openai.com/api-keys
- Olostep: https://olostep.com/dashboard

### 3. Run Locally

```bash
reflex run
```

Open: http://localhost:3000

---

## 🐳 Docker Deployment

```bash
# Copy and configure environment
cp .env.example .env

# Build and run
docker-compose up --build

# Or detached
docker-compose up -d --build
```

Access the app at http://localhost:3000

---

## ☁️ Cloud Deployment

### Railway
```bash
railway login
railway new
railway add
# Set env vars in Railway dashboard
railway up
```

### Render
1. Connect your GitHub repo to Render
2. Set `Build Command`: `pip install -r requirements.txt`
3. Set `Start Command`: `reflex run --env prod`
4. Add environment variables in Render dashboard

### VPS (Ubuntu)
```bash
# Install dependencies
sudo apt install python3.12 python3.12-venv libpango-1.0-0 libcairo2

# Clone and setup
git clone <your-repo>
cd multi_agent_research_assistant
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env

# Run with systemd or screen
reflex run --env prod
```

---

## 🔬 Research Workflow

1. **User enters a query** → Manager agent receives it
2. **Planner agent** generates 3-5 subtopics and search strategies  
3. **Olostep Answer API** called for quick initial evidence
4. **Judge agent** scores evidence (0.0–1.0)
   - ≥ 0.85 → proceed to analysis
   - < 0.85 → enter **Deep Research Loop**:
     - Search + Scrape (up to `max_depth` iterations)
     - Summarizer compresses content
     - Judge re-evaluates
     - Missing info gaps turned into new queries
5. **Analyst agent** generates professional markdown report
6. **Citation agent** validates and formats all references
7. **PDF + Markdown** files exported automatically

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# With async support
pytest tests/ -v --asyncio-mode=auto

# Run specific test class
pytest tests/test_workflows.py::TestCitationTool -v
```

---

## 🛠️ Troubleshooting

| Issue | Fix |
|---|---|
| `WeasyPrint` fails on Windows | Install GTK3: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer |
| `ModuleNotFoundError` | Ensure virtualenv is activated and `pip install -r requirements.txt` ran |
| Reflex port conflict | Change port in `rxconfig.py` |
| Olostep 401 errors | Check `OLOSTEP_API_KEY` in `.env` |
| OpenAI quota exceeded | Check billing at https://platform.openai.com/usage |

---

## 📦 Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| AI Agents | OpenAI API (chat completions) |
| Web Intelligence | Olostep APIs (Answer, Search, Scrape, Search+Scrape) |
| Frontend | Reflex |
| Structured Outputs | Pydantic v2 |
| Database | SQLAlchemy + SQLite/PostgreSQL |
| PDF Export | WeasyPrint |
| HTTP Client | HTTPX (async) |
| Logging | Rich + Python logging |

---

## 📄 License

MIT License — see [LICENSE](LICENSE)

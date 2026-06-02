# Research Agent

A multi-agent AI research assistant built in Python. This project uses specialized agents to plan research, collect evidence, judge quality, analyze findings, and generate citation-backed reports.

## Main Goal

The main goal is to automate high-quality research by organizing the process into multiple agents instead of relying on a single monolithic system.

This makes research more reliable, more explainable, and better suited for real-world question answering and report generation.

## How the Agents Work

### 1. Manager Agent
- Receives the user question.
- Orchestrates the research workflow.
- Sends tasks to the planner, judge, analyst, and citation agents.

### 2. Planner Agent
- Creates a research plan and search queries.
- Decides which topics need investigation and when to loop deeper.

### 3. Answer/Search Tools
- Calls APIs and web scraping tools.
- Gathers raw evidence and content for review.

### 4. Judge Agent
- Scores evidence for relevance and quality.
- If the score is too low, the system enters a deeper research loop.

### 5. Analyst Agent
- Synthesizes validated evidence into a report.
- Writes final narrative content and structure.

### 6. Citation Agent
- Formats references.
- Ensures the final report includes source attribution.

## Expected End Results

The project produces:
- A clean **Markdown research report**
- A formatted **PDF report**
- **Citation-backed output**
- A **live UI experience** showing the workflow and agent status

## Project Structure

- `app/agents/` — specialized agent logic
- `app/tools/` — API wrappers and web tools
- `app/workflows/` — research orchestration and evaluator logic
- `app/ui/` — frontend pages, components, and state
- `app/schemas/` — structured result schemas
- `app/services/` — API, storage, and tracing services
- `app/utils/` — helper utilities and formatting
- `tests/` — unit and integration tests
- `Dockerfile`, `docker-compose.yml` — container deployment
- `requirements.txt` — Python dependencies
- `.env.example` — sample environment configuration

## Quick Start

1. Copy the environment file:

```bash
cp .env.example .env
```

2. Add your API keys:

```env
OPENAI_API_KEY=sk-...
OLOSTEP_API_KEY=...
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./research.db
ENVIRONMENT=development
```

3. Install dependencies:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

4. Run locally:

```bash
reflex run
```

Open the app at `http://localhost:3000`.

## Docker

Build and run with Docker:

```bash
docker-compose up --build
```

## GitHub Setup

This project can be published to `https://github.com/Shridipa/Research-Agent`.

To complete the GitHub upload from this folder:

```bash
git init
git remote add origin https://github.com/Shridipa/Research-Agent
git add .
git commit -m "Initial commit: import project"
git push -u origin main
```

> If `main` is not the default branch on GitHub, replace it with `master` or the correct branch name.

## Notes

- Use valid OpenAI and Olostep API keys.
- The system is built to improve research results through repeated evidence validation.
- The final output is intended for research summaries, reports, and documentation.

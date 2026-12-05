# AI Research Assistant

A full-stack AI research application that turns a topic into a cited Markdown and PDF report. A LangGraph workflow coordinates planning, web research, source deduplication, summarization, report writing, review, revision, and export.

## Deliverables

- Complete source code with a clean project structure.
- Setup instructions, project overview, and usage examples.
- A high-level architecture diagram showing system components and the agent workflow.
- API documentation with endpoints, request/response formats, and examples.
- Dockerfiles and Docker Compose configuration for easy deployment and execution.

## Features

- Multi-agent workflow for planning, research, writing, reviewing, and revision.
- Tavily web search with URL and TF-IDF deduplication.
- Cited reports generated in Markdown and PDF formats.
- Live job progress, stage timing, source count, and review count.
- FastAPI Swagger documentation and CORS-enabled API.
- Responsive browser interface with light and dark themes.
- Persistent report storage through a Docker volume.
- Configurable OpenAI-compatible LLM provider and models.

## Screenshots

| 1. Research progress | 2. Review revision |
|---|---|
| ![Research progress](outputs/o1.png) | ![Review and revision](outputs/o2.png) |

| 3. Completed report | 4. Detailed analysis |
|---|---|
| ![Completed report](outputs/o3.png) | ![Detailed report analysis](outputs/o4.png) |

| 5. Conclusion and references |
|---|
| ![Conclusion and references](outputs/o5.png) |

## Architecture
![Architecture ](image.png)
### Components

| Component | Responsibility |
|---|---|
| Frontend | Collects topics, displays live stages, renders reports, and provides Markdown/PDF downloads. |
| FastAPI API | Creates research jobs, exposes status, and serves report files. |
| Planner | Converts the topic into sub-tasks and web search queries. |
| Researcher | Searches the web through Tavily and collects source material. |
| Deduplicator | Removes duplicate or highly similar sources using URL and TF-IDF checks. |
| Summarizer | Produces numbered, cited notes while retaining source metadata. |
| Writer | Creates the report sections and citation references. |
| Reviewer | Checks completeness and citation quality. It may request more searches or revision. |
| Exporter | Generates Markdown and Pango/WeasyPrint-backed PDF files. |

The reviewer workflow is bounded by `MAX_REVISIONS`, preventing an infinite revision loop.

## Project Structure

```text
ai_research_assistant/
├── backend/
│   ├── agents/          Planner, researcher, writer, and reviewer nodes
│   ├── api/routes.py    REST API endpoints
│   ├── reports/         Default local report directory
│   ├── services/        Markdown and PDF export
│   ├── tools/           Search, LLM, summarizer, and deduplicator
│   ├── workflow/        LangGraph state and workflow
│   ├── tests/           Backend tests
│   ├── config.py        Environment configuration
│   ├── main.py          FastAPI application
│   ├── requirements.txt Python dependencies
│   └── Dockerfile       Backend container
├── frontend/
│   ├── index.html       Complete browser UI
│   ├── nginx.conf       API proxy and static server configuration
│   └── Dockerfile       Frontend container
├── outputs/
│   ├── o1.png ... o5.png Demonstration screenshots
├── docker-compose.yml   Multi-container deployment
└── README.md
```

## Prerequisites

- Docker Engine and Docker Compose, or
- Python 3.12+ and a local web server for the static frontend.
- An OpenAI-compatible LLM API key.
- A Tavily API key for web search.

## Configuration

Create the backend environment file:

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env`:

```dotenv
LLM_API_KEY=your_llm_api_key
LLM_BASE_URL=https://api.groq.com/openai/v1
FAST_MODEL=openai/gpt-oss-20b
STRONG_MODEL=openai/gpt-oss-20b
TAVILY_API_KEY=your_tavily_api_key

```

## Run with Docker Compose

```bash
cp backend/.env.example backend/.env
# Add your LLM_API_KEY and TAVILY_API_KEY to backend/.env

docker compose up --build
```

Open:

- Web interface: http://localhost:3000
- API documentation: http://localhost:8000/docs
- Health endpoint: http://localhost:8000/health

Stop the containers:

```bash
docker compose down
```

To remove the persistent reports volume:
<!-- 
## Run Locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add API keys to .env
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

In a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Open http://localhost:5500.

The frontend uses port `3000` as Docker mode and port `8000` directly for local development.

### PDF Dependencies

PDF export requires Pango. Debian/Ubuntu:

```bash
sudo apt install libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b fonts-dejavu-core
```

Arch Linux:

```bash
sudo pacman -S pango
```

The Docker image installs these dependencies automatically. -->

## Usage

1. Open http://localhost:3000 or http://localhost:5500.
2. Enter a research topic containing 3–300 characters.
3. Submit the request.
4. Follow the live workflow stages.
5. Read the completed report in the browser.
6. Download it as Markdown or PDF.

Example topics:

- “Impact of solid-state batteries on electric vehicles”
- “Remote work and its effect on city populations”
- “Manchester City allegation of 115 charges”
- “AI in drug discovery”

## API Documentation

### Health Check

`GET /health`

Response:

```json
{
  "status": "ok"
}
```

### Start a Research Job

`POST /research`

Request:

```json
{
  "topic": "Impact of solid-state batteries on electric vehicles"
}
```

Validation:

- `topic`: string
- Minimum length: 3 characters
- Maximum length: 300 characters

Example:

```bash
curl -X POST http://localhost:8000/research \
  -H 'Content-Type: application/json' \
  -d '{"topic":"Impact of solid-state batteries on electric vehicles"}'
```

Response status: `202 Accepted`

```json
{
  "job_id": "3f9c2a1b7d40"
}
```

### Get Job Status

`GET /research/{job_id}`

Example:

```bash
curl http://localhost:8000/research/3f9c2a1b7d40
```

Response:

```json
{
  "job_id": "3f9c2a1b7d40",
  "topic": "Impact of solid-state batteries on electric vehicles",
  "status": "running",
  "stage": "summarizer",
  "history": ["planner", "researcher", "dedupe", "summarizer"],
  "sources": 14,
  "revisions": 0,
  "warnings": [],
  "error": null,
  "stages": ["planner", "researcher", "dedupe", "summarizer", "writer", "reviewer", "export"]
}
```

Possible `status` values:

- `queued`: Job created and waiting for background execution.
- `running`: Workflow is in progress.
- `done`: Report export completed.
- `failed`: Workflow stopped because of an error.

Possible `stage` values:

- `planner`
- `researcher`
- `dedupe`
- `summarizer`
- `writer`
- `reviewer`
- `export`

Unknown job IDs return `404 Not Found`.

### Download a Report

`GET /reports/{job_id}?format=md|pdf`

The default format is `md`.

Markdown example:

```bash
curl -o report.md 'http://localhost:8000/reports/3f9c2a1b7d40?format=md'
```

PDF example:

```bash
curl -o report.pdf 'http://localhost:8000/reports/3f9c2a1b7d40?format=pdf'
```

Responses:

- `200`: File download.
- `400`: Invalid format.
- `404`: Job unknown or report not ready.

With Docker Compose, requests to `/api/*` on port 3000 are proxied to the backend. For example:

```bash
curl -X POST http://localhost:3000/api/research \
  -H 'Content-Type: application/json' \
  -d '{"topic":"AI in drug discovery"}'
```

## Docker Configuration

### Backend Dockerfile

The backend image:

- Uses Python 3.12 slim.
- Installs Pango and fonts for PDF export.
- Installs Python dependencies.
- Runs FastAPI with Uvicorn on port 8000.

### Frontend Dockerfile

The frontend image:

- Uses Nginx Alpine.
- Serves `index.html` on port 80.
- Proxies `/api/` requests to `backend:8000`.

### Docker Compose

Docker Compose starts two services:

- `backend`: API on host port 8000.
- `frontend`: UI on host port 3000.

A named `reports` volume persists generated Markdown and PDF files at `/data/reports` in the backend container.



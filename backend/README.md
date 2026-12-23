# JobTrack API (backend)

The FastAPI back end for JobTrack, a placement application tracker. It stores companies and job applications, serves dashboard stats, and drafts follow-up emails. Locally it uses SQLite with no setup; in production the same code runs on PostgreSQL by changing `DATABASE_URL`.

On first start it creates the tables and loads the seed data (5 companies, 12 applications) from `app/seed_data.py`. Seeding runs only when the `companies` table is empty.

## Requirements

- Python 3.10 or newer (`python3 --version`)

## Run locally

Run every command from the `backend/` folder.

**1. Create and activate a virtual environment**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Create your `.env` file**

```bash
cp .env.example .env             # Windows: copy .env.example .env
```

The defaults work as they are. See [Environment variables](#environment-variables) to change them.

**4. Start the server**

```bash
uvicorn app.main:app --reload --port 8000
```

**5. Check it is running**

- Health check: <http://localhost:8000/health> returns `{"status": "ok"}`
- Interactive API docs: <http://localhost:8000/docs>

Stop the server with `Ctrl+C`. To start again from the seed data, stop the server, delete `jobtrack.db` and start it again.

## Run tests

With the virtual environment active, run from the `backend/` folder:

```bash
pytest
```

The tests use their own database file, `test_jobtrack.db`, which is deleted and reseeded at the start of every run, so your real `jobtrack.db` is never touched. They set `LLM_API_KEY` to empty, so no AI call is made and the follow-up tests check the template draft. Every row a test creates is deleted by that same test.

They cover the health check, list counts and order, the status and company filters, the 422 for an unknown status and invalid input, create then update then delete, the 404 and 409 error cases, `/stats`, and the template follow-up.

Run them from `backend/`: the test database path is relative to the folder you run `pytest` in, and `pytest.ini` lives there.

## Run with Docker

You need Docker installed and running. From the `backend/` folder:

```bash
docker build -t jobtrack-api .
docker run --rm -p 8000:8000 jobtrack-api
```

Then open <http://localhost:8000/health>. Stop the container with `Ctrl+C`.

The container listens on the port in the `PORT` environment variable, 8000 by default. Hosts such as Render and Railway set `PORT` for you. To try another port locally:

```bash
docker run --rm -e PORT=9000 -p 9000:9000 jobtrack-api
```

Pass other settings with `-e`, or with `--env-file .env` to use your `.env` file:

```bash
docker run --rm -p 8000:8000 --env-file .env jobtrack-api
```

`.dockerignore` keeps `.venv`, `.env`, `*.db`, `__pycache__` and `.pytest_cache` out of the image, so no secrets or local data are built into it. Without `DATABASE_URL`, the container uses its own SQLite file, which is lost when the container stops. To keep data, set `DATABASE_URL` to a PostgreSQL database such as Neon.

## Environment variables

Set these in `backend/.env` locally, or in your hosting platform's settings in production. Never commit `.env`.

| Variable | Meaning | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./jobtrack.db` |
| `CORS_ORIGINS` | Comma-separated front-end origins allowed to call the API, no trailing slash | `http://localhost:5173` |
| `LLM_API_KEY` | Google Gemini API key. When set, `/ai/follow-up` asks Gemini to write the draft | unset |

**PostgreSQL (for example Neon):**

```
DATABASE_URL=postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require
```

**AI follow-up drafts:** without `LLM_API_KEY`, `POST /ai/follow-up` returns a template draft with `"source": "template"`. With a key, it calls Google Gemini (with a 20-second timeout) and returns `"source": "llm"`. If the call fails for any reason, it falls back to the template, so the endpoint never returns a 500 because of the AI provider. The key is used only on the server and is never sent to the browser.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/companies` | All companies, sorted by name |
| POST | `/companies` | Create a company (409 if the name exists, ignoring case) |
| GET | `/applications` | List applications, newest first. Optional filters: `?status=` and `?company_id=` |
| GET | `/applications/{id}` | One application |
| POST | `/applications` | Create an application (404 if the company does not exist) |
| PUT | `/applications/{id}` | Update `role`, `status`, `salary_lpa` or `notes`; only the fields sent change |
| DELETE | `/applications/{id}` | Delete an application (204, empty body) |
| GET | `/stats` | Dashboard summary: totals, counts by status, per company, average offer |
| POST | `/ai/follow-up` | Follow-up email draft. Body: `{"application_id": 3, "tone": "formal"}` or `"friendly"` |

Invalid input returns 422. A missing record returns 404 with a `{"detail": "..."}` body.

## Try it from the terminal

With the server running:

```bash
curl http://localhost:8000/applications?status=interviewing

curl -X POST http://localhost:8000/applications \
  -H "Content-Type: application/json" \
  -d '{"company_id": 1, "role": "Data Analyst", "applied_on": "2026-12-01"}'

curl -X POST http://localhost:8000/ai/follow-up \
  -H "Content-Type: application/json" \
  -d '{"application_id": 3, "tone": "friendly"}'
```

## Project layout

```
backend/
├── app/
│   ├── main.py        # FastAPI app, CORS and all endpoints
│   ├── models.py      # SQLAlchemy models: Company, Application
│   ├── schemas.py     # Pydantic request/response models and validation
│   ├── database.py    # Engine and session, reads DATABASE_URL
│   ├── seed_data.py   # Seed data and the one-time seed loader
│   └── ai.py          # Follow-up draft: Gemini call with template fallback
├── tests/
│   └── test_api.py    # Pytest suite (TestClient, separate test database)
├── pytest.ini
├── Dockerfile         # python:3.12-slim image that starts Uvicorn on $PORT
├── .dockerignore
├── requirements.txt
└── .env.example
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `TypeError: unsupported operand type(s) for \|` or similar on start | Your Python is older than 3.10. Install 3.10+ and recreate `.venv` |
| `ModuleNotFoundError: No module named 'app'` | Run `uvicorn` from the `backend/` folder, not the repository root |
| `Address already in use` | Another process uses port 8000. Stop it, or start with `--port 8001` |
| Browser shows a CORS error | Add the front-end origin to `CORS_ORIGINS` (no trailing slash) and restart |
| Old or odd data | Stop the server, delete `jobtrack.db`, start again to reseed |

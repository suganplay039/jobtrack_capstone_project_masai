# JobTrack: A Placement Application Tracker

JobTrack is a web app for students in placement season. You record every job application, move it through its stages (applied, interviewing, offer, rejected), see a dashboard summary, and get a ready-to-send follow-up email draft. A React front end talks to a FastAPI back end that stores data in SQLite locally and PostgreSQL (Neon) in production. The follow-up draft comes from an LLM (Google Gemini) when an API key is set on the server, and from a built-in template otherwise. All data in the app is synthetic; salaries are in LPA (lakhs per annum, INR).

- **Live app:** <https://jobtrack-capstone-project-masai.vercel.app>
- **Live API:** <https://jobtrack-capstone-project-masai.onrender.com/> (interactive docs at [`/docs`](https://jobtrack-capstone-project-masai.onrender.com/docs))

## Tech stack

- **Front end:** React 19, Vite, Tailwind CSS v4, React Router, `fetch`
- **Back end:** Python 3.12, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.x
- **Database:** SQLite locally, PostgreSQL on Neon in production (switched by `DATABASE_URL`)
- **AI:** Google Gemini through the `google-genai` Python SDK, called only from the back end, with a template fallback
- **Tests:** Pytest with FastAPI's `TestClient`
- **Delivery:** Git and GitHub, Docker, GitHub Actions, Render (API), Vercel (front end)

## Run locally

You need Python 3.10 or newer and Node.js 20.19+ or 22.12+. Start the back end first, then the front end, each in its own terminal.

### Back end

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

The API runs at <http://localhost:8000> (docs at <http://localhost:8000/docs>). On first start it creates the tables and seeds 5 companies and 12 applications into `jobtrack.db`.

`backend/.env.example` variables:

| Variable | Meaning | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./jobtrack.db` |
| `CORS_ORIGINS` | Comma-separated front-end origins allowed to call the API, no trailing slash | `http://localhost:5173` |
| `LLM_API_KEY` | Google Gemini API key. When set, `/ai/follow-up` asks Gemini for the draft; when empty, it returns the template | unset |

### Front end

```bash
cd frontend
npm install
cp .env.example .env               # optional; Windows: copy .env.example .env
npm run dev
```

Open <http://localhost:5173>.

`frontend/.env.example` variables:

| Variable | Meaning | Default |
|---|---|---|
| `VITE_API_URL` | Base URL of the API, no trailing slash | `http://localhost:8000` |

## Run tests

From the `backend/` folder, with the virtual environment active:

```bash
pytest
```

The tests use a separate database file, `test_jobtrack.db`, recreated on every run, so `jobtrack.db` is never touched. They set `LLM_API_KEY` to empty, so no AI call is made. GitHub Actions runs `pytest -q` with Python 3.12 on every push to `main` (`.github/workflows/ci.yml`).

## Run with Docker

From the `backend/` folder:

```bash
docker build -t jobtrack-api .
docker run --rm -p 8000:8000 jobtrack-api
```

Then open <http://localhost:8000/health>. The container starts Uvicorn on the port in `PORT` (default 8000), for example `docker run --rm -e PORT=9000 -p 9000:9000 jobtrack-api`. Pass settings with `-e` or `--env-file .env`.

## API

All bodies are JSON. Errors use FastAPI's `{"detail": ...}` shape. Every application in a response has `id`, `company_id`, `company_name`, `role`, `status`, `applied_on`, `salary_lpa` and `notes`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check, returns `{"status": "ok"}` |
| GET | `/companies` | All companies, sorted by name |
| POST | `/companies` | Create a company; 409 if the name already exists (ignoring case), 422 for invalid input |
| GET | `/applications` | List applications, newest `applied_on` first (ties: higher `id` first). Optional filters `status` and `company_id`; 422 for an unknown `status` |
| GET | `/applications/{id}` | One application; 404 if it does not exist |
| POST | `/applications` | Create an application (201); 404 if `company_id` does not exist, 422 for invalid input |
| PUT | `/applications/{id}` | Partial update of `role`, `status`, `salary_lpa`, `notes`; only the fields sent change |
| DELETE | `/applications/{id}` | Delete one application (204, empty body); 404 if it does not exist |
| GET | `/stats` | Dashboard summary: `total`, `by_status`, `per_company`, `avg_offer_lpa` |
| POST | `/ai/follow-up` | Follow-up email draft for `{"application_id": 3, "tone": "formal"}` or `"friendly"`; returns `source` (`llm` or `template`) and `draft`; 404 if the application does not exist |

## Screens

| Route | Screen | Description |
|---|---|---|
| `/` | Dashboard | Total applications, one card per status with its count, the average offer in LPA ("No offers yet" when there are none), and the number of applications per company |
| `/applications` | Applications | One card per application with company, role, status badge and applied date. Status filter buttons (All, Applied, Interviewing, Offer, Rejected) re-fetch from the API. Each card links to its detail page and has a Delete button that asks for confirmation |
| `/applications/new` | Add application | Form with company (dropdown loaded from the API), role, status, applied date, salary and notes. API validation errors appear under each field; on success it returns to the list |
| `/applications/:id` | Detail | All fields of one application, a dropdown that changes the status through `PUT`, and a "Draft follow-up" button with a Formal/Friendly tone choice that shows the draft and whether it came from `llm` or `template` |

A navigation bar with Dashboard, Applications and Add application is on every page. Each screen shows a loading message while it waits and a readable error if the API fails. The layout is a single column on a phone.

## Deployment notes

| Part | Hosted on | Environment variables (names only) |
|---|---|---|
| Database | Neon (PostgreSQL) | None; its connection string goes into `DATABASE_URL` on Render |
| Back end (`backend/`) | Render | `DATABASE_URL`, `CORS_ORIGINS` (the Vercel URL, no trailing slash), `LLM_API_KEY` (optional; without it the API uses template drafts). Render sets `PORT` |
| Front end (`frontend/`) | Vercel, deployed from GitHub with Root Directory `frontend` | `VITE_API_URL` (the Render API URL, no trailing slash) |
| CI | GitHub Actions | None; the tests need no secrets |

- Variables are set in each platform's dashboard, not in the code. Only the `.env.example` files are committed; `.env` files and `*.db` files are listed in `.gitignore`.
- `frontend/vercel.json` rewrites every path to `/index.html`, so deep links such as `/applications/3` work after a browser refresh.
- `VITE_API_URL` is built into the front-end files, so redeploy on Vercel after changing it.
- The API key is read only by the back end and never sent to the browser.

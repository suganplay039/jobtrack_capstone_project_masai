# JobTrack: A Placement Application Tracker

Every placement season, a fresher applies to dozens of companies. The applications live in WhatsApp messages, email threads and half-remembered notes, so follow-ups are missed, offers are compared from memory and nobody can say how many applications are still "in progress". A small campus placement cell wants one simple web app where a student can record every application, move it through its stages, see a summary, and get a ready-to-send follow-up email draft.

Build that app: **JobTrack**, a React front end talking to a FastAPI back end backed by a PostgreSQL database, with automated tests, a container image, a CI workflow and a public deployment. You may use an AI coding tool.

All data in this project is **synthetic and fictional**. Company names are used only to make the scenario realistic; nothing here is real hiring data. Salaries are in **LPA** (lakhs per annum, INR).

---

## Tech stack (fixed)

| Layer | Use |
|---|---|
| Front end | React (Vite), Tailwind CSS, React Router, `fetch` |
| Back end | Python 3.10+, FastAPI, Uvicorn, Pydantic, SQLAlchemy 2.x |
| Database | SQLite locally; PostgreSQL on Neon in production (the same code, switched by one `DATABASE_URL` setting) |
| Tests | Pytest with FastAPI's `TestClient` |
| Delivery | Git + GitHub, Dockerfile, GitHub Actions, Render or Railway (API), Vercel (React app) |
| AI | One LLM API call made **only from the back end**; an offline fallback when no key is set |

One repository, one `main` branch, two folders: `backend/` and `frontend/`.

---

## Data

Two tables. One company has many applications.

**`companies`**

| Column | Type | Rule |
|---|---|---|
| `id` | integer | primary key |
| `name` | text, max 80 | required, unique (case-insensitive check in the API) |
| `city` | text, max 60 | required |

**`applications`**

| Column | Type | Rule |
|---|---|---|
| `id` | integer | primary key |
| `company_id` | integer | foreign key to `companies.id`, required |
| `role` | text, 2–120 chars | required |
| `status` | text | one of `applied`, `interviewing`, `offer`, `rejected`; default `applied` |
| `applied_on` | date | required |
| `salary_lpa` | number | optional; if given, must be greater than 0 |
| `notes` | text, max 500 | default empty |

### Seed data (use exactly this file, `backend/app/seed_data.py`)

On startup, if the `companies` table is empty, insert the companies in the order listed (ids 1 to 5), then the applications in the order listed (ids 1 to 12). Seeding must run only once.

```python
COMPANIES = [
    ("Zomato", "Gurugram"),
    ("Razorpay", "Bengaluru"),
    ("Swiggy", "Bengaluru"),
    ("Freshworks", "Chennai"),
    ("Postman", "Bengaluru"),
]
# (company_name, role, status, applied_on, salary_lpa, notes)
APPLICATIONS = [
    ("Zomato", "Frontend Developer", "applied", "2026-11-03", 12.0, "Referred by a senior"),
    ("Zomato", "Backend Developer", "rejected", "2026-10-21", 14.0, ""),
    ("Razorpay", "Full Stack Developer", "interviewing", "2026-11-10", 18.0, "Round 2 on Monday"),
    ("Razorpay", "SDE Intern", "offer", "2026-09-30", 6.0, "Stipend per month converted to LPA"),
    ("Swiggy", "Frontend Developer", "applied", "2026-11-18", 11.5, ""),
    ("Swiggy", "Python Developer", "interviewing", "2026-11-05", 13.0, "Take-home assignment due Friday"),
    ("Swiggy", "SDE 1", "rejected", "2026-10-12", 16.0, ""),
    ("Freshworks", "Full Stack Developer", "applied", "2026-11-20", 10.0, ""),
    ("Freshworks", "QA Engineer", "offer", "2026-10-25", 8.5, "Joining date to be confirmed"),
    ("Postman", "Frontend Developer", "interviewing", "2026-11-12", 15.0, "System design round pending"),
    ("Postman", "API Developer", "applied", "2026-11-22", 14.5, ""),
    ("Postman", "SDE Intern", "rejected", "2026-09-18", 5.0, ""),
]
```

---

## API specification

Base path is the server root. All bodies are JSON. Errors use FastAPI's `{"detail": ...}` shape.

| Method and path | What it does | Success | Errors |
|---|---|---|---|
| `GET /health` | Liveness check, returns `{"status": "ok"}` | 200 | – |
| `GET /companies` | All companies sorted by name | 200 | – |
| `POST /companies` | Create a company | 201 | 409 if the name already exists (ignoring case), 422 for invalid input |
| `GET /applications` | List applications, newest `applied_on` first (ties: higher `id` first). Optional query filters `status` and `company_id` | 200 | 422 for an unknown `status` |
| `GET /applications/{id}` | One application | 200 | 404 |
| `POST /applications` | Create an application | 201 | 404 if `company_id` does not exist, 422 for invalid input |
| `PUT /applications/{id}` | Partial update of `role`, `status`, `salary_lpa`, `notes` (only the fields sent change) | 200 | 404, 422 |
| `DELETE /applications/{id}` | Delete one application | 204, empty body | 404 |
| `GET /stats` | Summary for the dashboard (below) | 200 | – |
| `POST /ai/follow-up` | Body `{"application_id": 3, "tone": "formal" or "friendly"}`. Returns a follow-up email draft | 200 | 404 if the application does not exist |

Every application in a response also carries `company_name` (the joined company name). Application responses have exactly these fields: `id`, `company_id`, `company_name`, `role`, `status`, `applied_on`, `salary_lpa`, `notes`.

### `GET /stats` response

```json
{
  "total": 12,
  "by_status": {"applied": 4, "interviewing": 3, "offer": 2, "rejected": 3},
  "per_company": [{"company": "Postman", "applications": 3}, "..."],
  "avg_offer_lpa": 7.25
}
```

- `by_status` always contains all four statuses, with 0 when none.
- `per_company` is sorted by application count (highest first), then by company name. Use one SQL query with a join and `GROUP BY`.
- `avg_offer_lpa` is the average `salary_lpa` of applications with status `offer`, rounded to 2 decimals, or `null` if there are none.

### `POST /ai/follow-up` response

```json
{"application_id": 3, "source": "template", "draft": "Hi team at Razorpay,\n\nI applied for ..."}
```

- If the environment variable `LLM_API_KEY` is set, call the LLM provider of your choice from the **back end** to write the draft and return `"source": "llm"`. The prompt must include the company, role, applied date and the requested tone.
- If the key is missing, or the provider call fails, return a **template draft** with `"source": "template"`. The endpoint must never return a 500 because of the AI provider.
- The key must never appear in the front-end code, the repository or the browser's network tab.

The template draft (used by the tests) has this shape, with `tone` choosing the greeting and closing:

- `formal`: greeting `Dear Hiring Team at <company>,` and closing `Yours sincerely,`
- `friendly`: greeting `Hi team at <company>,` and closing `Thanks a lot,`
- The body mentions the role and the applied date written as `10 Nov 2026`, then asks for a status update.

### Settings (environment variables)

| Variable | Used by | Meaning | Default |
|---|---|---|---|
| `DATABASE_URL` | back end | SQLAlchemy URL | `sqlite:///./jobtrack.db` |
| `CORS_ORIGINS` | back end | Comma-separated allowed front-end origins | `http://localhost:5173` |
| `LLM_API_KEY` | back end | Enables the real LLM call | unset |
| `VITE_API_URL` | front end | Base URL of the API | `http://localhost:8000` |

Real values go in `.env` files that are listed in `.gitignore`. Commit only `.env.example` files.

---

## Front end specification

Four screens, built with Tailwind, one component per page, routes handled by React Router.

| Route | Screen | Must have |
|---|---|---|
| `/` | Dashboard | Total applications, one card per status with its count, the per-company list, and the average offer in LPA (show "No offers yet" when it is `null`) |
| `/applications` | Applications list | One row or card per application (company, role, status badge, applied date). A status filter (All, Applied, Interviewing, Offer, Rejected) that re-fetches from the API. A Delete button with a confirmation. Link to the detail page |
| `/applications/new` | Add application | A controlled form: company (dropdown loaded from the API), role, status, applied date, salary, notes. Shows validation errors from the API. On success go to the list |
| `/applications/:id` | Detail | All fields, a control to change the status (calls `PUT`), and a "Draft follow-up" button with a tone choice that shows the returned draft and whether it came from `llm` or `template` |

Every screen that loads data shows a **loading** message while waiting and a readable **error** message if the API fails. A navigation bar with links to Dashboard, Applications and Add application is visible on every page. The layout works on a phone-width screen (single column) and a desktop screen.

---

## Tasks

**1. Repository and spec.** Create one GitHub repository with `backend/` and `frontend/` folders. Write a short `SPEC.md` containing three user stories and acceptance criteria drawn from the tables above.

**2. Back end.**
- Create the FastAPI app, the two SQLAlchemy models and the seed loader (SQLite locally).
- Implement `GET /health`, the companies endpoints, all five applications endpoints (with the filters) and `GET /stats`.
- Validate input with Pydantic models and return the exact status codes in the specification.
- Add `POST /ai/follow-up`: the template fallback first, then the LLM call.

**3. Front end.**
- Create the Vite React app, install Tailwind and React Router.
- Build the navigation bar and the four screens with the data from the API, including the "Draft follow-up" button on the detail page.
- Use `fetch` inside `useEffect` for loading, `useState` for data, loading, error and form fields.

**4. Wiring.** Enable CORS for the front-end origin through `CORS_ORIGINS` and read the API address from `VITE_API_URL`. Check C1 to C12 below against your running API.

**5. Tests.** Add Pytest tests with `TestClient`, using a separate test database so the real data is never touched. Cover at least: health, list counts, status filter, the 422 for an unknown status, create then update then delete, the 404 and 409 error cases, `/stats` and the template follow-up.

**6. Container and CI.**
- Write a `Dockerfile` for the back end that starts Uvicorn on the port given by the `PORT` environment variable (default 8000). Build it and check `/health` from the container.
- Write a GitHub Actions workflow that runs the Pytest suite on every push to `main`.

**7. Deployment.**
- Create a PostgreSQL database on Neon and set `DATABASE_URL` for the deployed API.
- Deploy the back end to Render or Railway, with the environment variables set in the platform and not in the code.
- Deploy the front end to Vercel from GitHub with `VITE_API_URL` pointing to the deployed API. Make deep links such as `/applications/3` work after a browser refresh.
- Set `CORS_ORIGINS` on the API to the Vercel URL (no trailing slash).

**8. README.** Write `README.md` as described below.

---

## Reference checkpoints (measured on the seed data above)

Run on a fresh database. These were produced by a reference implementation of the API specification above.

| # | Request | Expected |
|---|---|---|
| C1 | `GET /health` | 200, `{"status": "ok"}` |
| C2 | `GET /companies` | 200, 5 companies in this order: Freshworks, Postman, Razorpay, Swiggy, Zomato |
| C3 | `GET /applications` | 200, 12 items; the first three are id 11 (Postman, API Developer), id 8 (Freshworks, Full Stack Developer), id 5 (Swiggy, Frontend Developer) |
| C4 | `GET /applications?status=interviewing` | 200, 3 items in this order: id 10 (Postman), id 3 (Razorpay), id 6 (Swiggy) |
| C5 | `GET /applications?company_id=3` | 200, 3 items (all Swiggy) |
| C6 | `GET /applications?status=bogus` | 422 |
| C7 | `GET /applications/3` | 200, `company_name` "Razorpay", role "Full Stack Developer", status "interviewing", `applied_on` "2026-11-10", `salary_lpa` 18.0, notes "Round 2 on Monday" |
| C8 | `POST /applications` with `{"company_id": 1, "role": "Data Analyst", "applied_on": "2026-12-01"}` | 201, `id` 13, `company_name` "Zomato", `status` "applied", `salary_lpa` null, `notes` "" |
| C9 | `PUT /applications/13` with `{"status": "interviewing"}`, then `DELETE /applications/13`, then `GET /applications/13` | 200 with status "interviewing"; 204; 404 with `{"detail": "Application not found"}` |
| C10 | `POST /applications` with `company_id` 99 / with `role` "D" / `POST /companies` with `{"name": "zomato", "city": "Delhi"}` | 404 / 422 / 409 |
| C11 | `GET /stats` (on a fresh database, before the record in C8 is created) | `total` 12; `by_status` applied 4, interviewing 3, offer 2, rejected 3; `avg_offer_lpa` 7.25; `per_company` in order Postman 3, Swiggy 3, Freshworks 2, Razorpay 2, Zomato 2 |
| C12 | `POST /ai/follow-up` with `{"application_id": 3, "tone": "friendly"}` and no `LLM_API_KEY` | 200, `source` "template", `draft` starts with "Hi team at Razorpay," and mentions "Full Stack Developer" and "10 Nov 2026" |

---

## README requirements

`README.md` at the repository root must contain, in this order:

1. One-paragraph description and the live front-end URL and live API URL.
2. Tech stack list.
3. **Run locally**: exact commands for the back end (virtual environment, install, start) and the front end (install, start), and the `.env.example` variables.
4. **Run tests**: the single Pytest command.
5. **Run with Docker**: the build and run commands.
6. **API table**: method, path, purpose for every endpoint.
7. One screenshot or short description for each of the four screens.
8. **Deployment notes**: where each part is hosted and which environment variables are set where (names only, never values).

## Quality gate (all must be true at submission)

- [ ] C1 to C12 pass against the **deployed** API (use `/docs` on the live URL).
- [ ] The deployed app shows the seeded data, and adding, changing the status of and deleting an application works from the live front end.
- [ ] Refreshing `/applications/3` on the live site does not give a 404 page.
- [ ] The browser console and network tab show no CORS error.
- [ ] No secret (database URL with password, API key) appears anywhere in the repository or its history.
- [ ] `pytest` passes locally and the latest GitHub Actions run on `main` is green.
- [ ] The Docker image builds and `/health` answers from the container.
- [ ] `README.md` has all eight sections and the commands in it work on a clean clone.
- [ ] Commit history shows small, meaningful commits.

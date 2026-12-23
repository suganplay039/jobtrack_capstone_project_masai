# JobTrack web app (frontend)

The React front end for JobTrack, a placement application tracker. Students record their job applications, move them through stages, see a summary dashboard and get a follow-up email draft. It talks to the JobTrack API (the FastAPI back end in `../backend`) with `fetch`.

Built with React, Vite, Tailwind CSS v4 and React Router.

## Requirements

- Node.js 20.19+ or 22.12+ (`node --version`), as required by Vite
- The back end running, by default at <http://localhost:8000>. See [`../backend/README.md`](../backend/README.md).

## Run locally

Run every command from the `frontend/` folder.

**1. Start the back end first** (in another terminal), as described in the backend README.

**2. Install dependencies**

```bash
cd frontend
npm install
```

**3. (Optional) Point the app at a different API**

The app calls `http://localhost:8000` by default. To change it:

```bash
cp .env.example .env             # Windows: copy .env.example .env
```

Then edit `VITE_API_URL` in `.env`. Restart `npm run dev` after any change to `.env`.

**4. Start the dev server**

```bash
npm run dev
```

Open <http://localhost:5173>. You should see the dashboard with 12 seeded applications.

## Scripts

| Command | What it does |
|---|---|
| `npm run dev` | Start the dev server with hot reload at <http://localhost:5173> |
| `npm run build` | Build the production files into `dist/` |
| `npm run preview` | Serve the built `dist/` locally to check the production build |

## Environment variables

| Variable | Meaning | Default |
|---|---|---|
| `VITE_API_URL` | Base URL of the JobTrack API, no trailing slash | `http://localhost:8000` |

Vite reads this when you run `npm run dev` or `npm run build`, and builds it into the JavaScript the browser downloads. Put only public values here, never a secret. The AI key lives on the back end only.

## Screens

| Route | Screen | What you can do |
|---|---|---|
| `/` | Dashboard | See the total, a count for each status, applications per company and the average offer in LPA ("No offers yet" when there are none) |
| `/applications` | Applications | Browse all applications, filter by status (All, Applied, Interviewing, Offer, Rejected), open one, or delete one after a confirmation |
| `/applications/new` | Add application | Fill in company, role, status, applied date, salary and notes. Errors from the API appear under each field. On success you go back to the list |
| `/applications/:id` | Detail | See every field, change the status, and click "Draft follow-up" (formal or friendly) to get an email draft. It shows whether the draft came from the AI (`llm`) or the `template` |

Every screen shows a loading message while it waits for the API and a readable error if the request fails. The layout is one column on a phone and wider on a desktop.

## Project layout

```
frontend/
├── index.html
├── vite.config.js            # React + Tailwind plugins
├── vercel.json               # Sends every path to index.html, so deep links work on Vercel
├── .env.example
└── src/
    ├── main.jsx              # Mounts the app inside BrowserRouter
    ├── App.jsx               # Navigation bar and routes
    ├── api.js                # API base URL, fetch helper, error and date helpers
    ├── index.css             # Tailwind import
    ├── components/
    │   ├── Navbar.jsx
    │   └── StatusBadge.jsx
    └── pages/
        ├── Dashboard.jsx
        ├── Applications.jsx
        ├── AddApplication.jsx
        └── ApplicationDetail.jsx
```

## Deploying to Vercel

1. Import the GitHub repository in Vercel and set **Root Directory** to `frontend`. Vercel detects Vite, so the build command is `npm run build` and the output folder is `dist`.
2. Under **Environment Variables**, set `VITE_API_URL` to the deployed API URL, with no trailing slash.
3. Deploy. `vercel.json` makes a refresh on a page such as `/applications/3` load the app instead of a 404.
4. On the back end, set `CORS_ORIGINS` to your Vercel URL (no trailing slash), or the browser will block the API calls.

If you change `VITE_API_URL` later, redeploy, because the value is built into the files.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Could not reach the server. Is the API running?" | Start the back end, and check that `VITE_API_URL` matches its address |
| CORS error in the browser console | Add the app's origin (for example `http://localhost:5173`) to `CORS_ORIGINS` on the back end and restart it |
| A change to `.env` has no effect | Stop and restart `npm run dev` (or rebuild and redeploy) |
| `Port 5173 is in use` | Stop the other process, or run `npm run dev -- --port 5174` and add that origin to `CORS_ORIGINS` |
| Refreshing `/applications/3` gives a 404 on the live site | Make sure `vercel.json` is in `frontend/` and Vercel's Root Directory is `frontend` |

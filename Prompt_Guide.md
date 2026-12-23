# JobTrack Prompt Guide, Session 2: test it and put it online

This continues from the Session 1 guide. The routine is the same: **prompt → read → check → commit**.

| Layer | You add | It works when |
|---|---|---|
| 11 | Tests | `pytest -q` passes |
| 12 | Automatic tests on GitHub | A green tick on `main` |
| 13 | Docker | `/health` answers from the container |
| 14 | Neon database | You have a connection string, kept private |
| 15 | API online (Render) | Live `/health` and 12 applications |
| 16 | React app online (Vercel) | Your live page opens |
| 17 | Connect the two | Live dashboard loads; `/applications/3` survives a refresh |
| 18 | README | A classmate can run your project from it |
| 19 | Real AI draft | Source shows `llm` |

All of these layers are needed for submission, even if we don't finish them in class.

**Before you start:** your app works on your laptop, your code is in a GitHub repository, and you have Neon, Render and Vercel accounts.

**If only your API is ready:** do Layers 11–15 now. Finish the React pages, then do 16–18.

**Keep it private:** your Neon connection string contains a password. Never put it in code, chat, a prompt, a screenshot or a shared screen.

---

## Layer 11: Tests

**Prompt**

```text
Layer 11: automated tests for the back end. Do not change the app code.

- Create backend/pytest.ini with pythonpath = .
- Create backend/tests/test_api.py using FastAPI's TestClient.
- Before importing the app, set DATABASE_URL to sqlite:///./test_jobtrack.db and set
  LLM_API_KEY to an empty string. Delete the old test database file first.
- If the app creates tables or seeds data in a startup or lifespan function,
  make sure that code runs during the tests.
- Cover every case listed under "5. Tests" in specifications.md.
- Any row created by a test must be deleted by the same test.
```

**Understand the code**

```python
os.environ["DATABASE_URL"] = f"sqlite:///./{TEST_DB}"
os.environ["LLM_API_KEY"] = ""
```

These lines run before the app is imported. They keep the tests away from your real data and from paid AI calls.

```python
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
```

`assert` means "this must be true". If it isn't, the test fails and shows what it got.

**Check:** from `backend/`, with the virtual environment active, run `pytest -q`. Then change one expected number, see the test fail, and change it back.

**Commit:** "Add API tests"

---

## Layer 12: Automatic tests on GitHub

**Prompt**

```text
Layer 12: a GitHub Actions workflow. Do not change any app code.

- Create .github/workflows/ci.yml in the project root, not inside backend/.
- Run on every push to main.
- Use Python 3.12 and the backend folder. Install requirements.txt, then run pytest -q.
- No secrets are needed.
```

**Understand the code**

```yaml
on:
  push:
    branches: [main]
```

Every push to `main` starts the workflow.

```yaml
      - run: pip install -r requirements.txt
      - run: pytest -q
```

GitHub runs the same commands you ran, on a clean computer.

**Check:** run `git branch`. If it says `master`, run `git branch -M main`. Commit and push with `git push -u origin main`, then open the **Actions** tab on GitHub. If it's red, open the failed step and read its last lines.

**Commit:** "Add CI workflow"

---

## Layer 13: Docker

**Prompt**

```text
Layer 13: a Docker image for the back end.

- Create backend/Dockerfile using python:3.12-slim.
- Copy requirements.txt and install it before copying the rest of the code.
- Start Uvicorn with app.main:app on 0.0.0.0, using the PORT environment variable,
  default 8000.
- Create backend/.dockerignore with .venv, .env, *.db, __pycache__ and .pytest_cache.
```

**Understand the code**

```dockerfile
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
```

- `0.0.0.0` lets requests from outside the container reach the app.
- `${PORT:-8000}` means: use `PORT` if it's set, otherwise 8000.

**Check:** open Docker Desktop, stop your local server, then run this from `backend/`:

```bash
docker build -t jobtrack-api .
docker run --rm -p 8000:8000 jobtrack-api
```

Open `http://localhost:8000/health`. Press `Ctrl+C` to stop the container.

**Commit:** "Add Dockerfile"

---

## Layer 14: Neon database

No prompt here. You do this one yourself, because it involves a password.

1. Sign in to Neon and create a project named `jobtrack`.
2. Click **Connect**. Keep the branch, database and role it suggests.
3. Copy the whole connection string. It starts with `postgresql://` and includes `sslmode=require`.
4. Keep it for the next layer. You'll paste it only into Render.

**Understand it**

- SQLite is a file on your laptop. Neon is a PostgreSQL database online.
- The code stays the same. Only `DATABASE_URL` changes.
- You don't create the tables yourself. The API creates them and adds the seed data when it first starts.

**Check:** `requirements.txt` includes `psycopg2-binary`. Python needs it to talk to PostgreSQL.

---

## Layer 15: API online with Render

No prompt here either. Push your latest code to `main` first and make sure Actions is green.

1. In Render, choose **New → Web Service** and connect your GitHub repository.
2. Fill in these settings:

| Setting | Value |
|---|---|
| Branch | `main` |
| Root Directory | `backend` |
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance type | Free |

3. Add these environment variables:

| Name | Value |
|---|---|
| `DATABASE_URL` | Your Neon connection string |
| `CORS_ORIGINS` | `http://localhost:5173` (we change it in Layer 17) |
| `PYTHON_VERSION` | `3.12.8` |

4. Create the service and watch the log until it says the app is live.

**Understand it**

- `Root Directory` tells Render the API is inside `backend`.
- `$PORT` is chosen by Render, so we don't write a fixed number.
- A free service goes to sleep when nobody uses it. The first request can take a minute. Wait before you decide it's broken.

**Check on your live URL:**

- `/health` says ok
- `/applications` shows 12 applications
- `/stats` shows an average offer of 7.25

Save your live API URL.

---

## Layer 16: React app online with Vercel

**Prompt**

```text
Layer 16: prepare the front end for Vercel.

- Create frontend/vercel.json with a rewrite that sends every path to /index.html.
- Search frontend/src for any hard-coded http://localhost:8000. Only src/api.js may
  contain it, as the default for VITE_API_URL.
- Do not change anything else.
```

**Understand the code**

```json
{ "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }] }
```

There is no file called `/applications/3` on the server. This rule always sends `index.html`, and React Router then shows the right page.

**Commit and push:** "Prepare front end for Vercel"

**Then in Vercel:**

1. Create a new project and import your GitHub repository.
2. Next to **Root Directory**, click **Edit** and choose `frontend`.
3. Add the environment variable `VITE_API_URL` with your live API URL, without a `/` at the end.
4. Click **Deploy**.

**Understand it:** Vite puts `VITE_API_URL` into the app when it is built. If you change it later, you must **redeploy**. Anyone can see `VITE_` values in the browser, so never put a secret in one.

**Check:** your live page opens and shows the navigation bar. The dashboard will show an error for now, because the API doesn't trust this website yet. We fix that next.

---

## Layer 17: Connect the two

1. Copy your live app's address from the browser, for example `https://jobtrack-demo.vercel.app`. Leave out the `/` at the end.
2. In Render, open your service's environment variables.
3. Change `CORS_ORIGINS` to that address. Save and wait for the service to restart.

**Understand it:** CORS is the list of websites allowed to call your API from a browser. The address must match exactly.

**Check on your live app:**

- [ ] The dashboard shows your data
- [ ] You can add an application, change its status and delete it
- [ ] Refreshing `/applications/3` still shows the page
- [ ] The browser console shows no CORS error

**Then check C1–C12 on the live API.** Do C11 before C8, because C8 adds a row. If you've already added rows, the new id may be higher than 13. Use the id you get.

---

## Layer 18: README

**Prompt**

```text
Layer 18: write README.md in the project root.

- Use the eight sections under "README requirements" in specifications.md, in that order.
- Read my code first, so every command, endpoint and variable name is correct.
- Live app: [your Vercel URL]
- Live API: [your Render URL]
- Give environment variable names only, never their values.
- Do not describe features that are not in my code.
```

**Check:** clone your repository into a new folder and follow your own README. Fix anything that doesn't work.

**Look for secrets:** run `git log --all --oneline -- .env backend/.env frontend/.env`. It should print nothing. Then run `git grep -n "neon.tech"` and make sure no real connection string appears.

If a password or key was ever committed, change it in Neon or with your AI provider straight away. Deleting the file isn't enough, because Git keeps the history.

**Commit:** "Add README"

---

## Layer 19: Real AI draft

Do this after your live app works.

**Prompt**

```text
Layer 19: add the LLM call to POST /ai/follow-up. My provider is [provider name].

- If LLM_API_KEY is set, call the provider from backend/app/ai.py and return source "llm".
- Include the company, role, applied date and tone in the prompt.
- Set a timeout. If the key is missing or the call fails for any reason, return the
  template with source "template". Never return a 500 because of the provider.
- Read the key only from the environment. Never log it or send it to the front end.
- If this needs a new library, add it to requirements.txt.
- Do not change the front end.
```

**Understand the code**

```python
if key:
    try:
        return "llm", llm_draft(company, role, applied_on, tone, key)
    except Exception:
        pass
return "template", template_draft(company, role, applied_on, tone)
```

We try the AI first. If anything goes wrong, the user still gets the template.

**Check:**

- Put your key in `backend/.env` and restart. The source shows `llm`.
- Change the key to a wrong value and restart. The source shows `template`, with no error page.
- `pytest -q` still passes.

To use it online, add `LLM_API_KEY` in Render only. Never add it in Vercel.

**Commit:** "Add LLM follow-up with fallback"

---

## When something goes wrong

| What you see | Check first |
|---|---|
| Actions never starts | Is your branch `main`? Is `.github` in the project root? |
| Render can't find `requirements.txt` | Is Root Directory `backend`? |
| Render can't connect to the database | Did you paste the whole Neon string, with no spaces or quotes? |
| The live site calls `localhost:8000` | Set `VITE_API_URL` in Vercel, then redeploy |
| CORS error | Does `CORS_ORIGINS` match the address exactly, with no `/` at the end? |
| CORS error, but the address is right | Open the live `/health`. The API may be asleep or failing |
| 404 after refreshing a page | Is `vercel.json` inside `frontend/`? |

**Prompt for a deployment error**

```text
I am on Layer [number], deploying to [Render or Vercel].
I expected: [what should happen]
Here are the last lines of the log, with passwords and keys removed:
[paste the log]

Explain the cause in simple words first. Then suggest the smallest fix.
Tell me whether to change my code or a setting on the website.
```

Read the log before you paste it, and remove any password, key or connection string.

---

## Before you submit

Go through the **Quality gate** in `bsai_capstone_project.md` and tick each item only when you've seen it work.

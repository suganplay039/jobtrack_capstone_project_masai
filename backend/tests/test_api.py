"""API tests for JobTrack. Run from the backend/ folder with: pytest

They use their own SQLite file (test_jobtrack.db), never the real database.
Every row a test creates is deleted by that same test, so the seed data
(5 companies, 12 applications) is the same at the start of every test.
"""
import os

# ---- Test settings: these must be set BEFORE the app is imported ----
TEST_DB_FILE = "test_jobtrack.db"
if os.path.exists(TEST_DB_FILE):
    os.remove(TEST_DB_FILE)  # start every run from a fresh, freshly seeded database

os.environ["DATABASE_URL"] = f"sqlite:///./{TEST_DB_FILE}"
os.environ["LLM_API_KEY"] = ""  # empty key -> template drafts, no network calls

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    # Using TestClient as a context manager runs the app's lifespan,
    # which creates the tables and seeds the data.
    with TestClient(app) as c:
        yield c


def new_application(client, **overrides):
    """Create an application and return its JSON. Caller must delete it."""
    body = {"company_id": 1, "role": "Data Analyst", "applied_on": "2026-12-01"}
    body.update(overrides)
    res = client.post("/applications", json=body)
    assert res.status_code == 201, res.text
    return res.json()


# ---- Health ----

def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


# ---- List counts and order ----

def test_companies_sorted_by_name(client):
    res = client.get("/companies")
    assert res.status_code == 200
    names = [c["name"] for c in res.json()]
    assert names == ["Freshworks", "Postman", "Razorpay", "Swiggy", "Zomato"]


def test_list_applications_count_and_order(client):
    res = client.get("/applications")
    assert res.status_code == 200
    apps = res.json()
    assert len(apps) == 12
    assert [a["id"] for a in apps[:3]] == [11, 8, 5]
    assert apps[0]["company_name"] == "Postman"
    assert apps[0]["role"] == "API Developer"


def test_application_has_exact_fields(client):
    app_json = client.get("/applications/3").json()
    assert set(app_json) == {
        "id", "company_id", "company_name", "role",
        "status", "applied_on", "salary_lpa", "notes",
    }


def test_get_one_application(client):
    res = client.get("/applications/3")
    assert res.status_code == 200
    assert res.json() == {
        "id": 3,
        "company_id": 2,
        "company_name": "Razorpay",
        "role": "Full Stack Developer",
        "status": "interviewing",
        "applied_on": "2026-11-10",
        "salary_lpa": 18.0,
        "notes": "Round 2 on Monday",
    }


# ---- Filters ----

def test_status_filter(client):
    res = client.get("/applications", params={"status": "interviewing"})
    assert res.status_code == 200
    apps = res.json()
    assert [a["id"] for a in apps] == [10, 3, 6]
    assert all(a["status"] == "interviewing" for a in apps)


def test_company_filter(client):
    res = client.get("/applications", params={"company_id": 3})
    assert res.status_code == 200
    apps = res.json()
    assert len(apps) == 3
    assert all(a["company_name"] == "Swiggy" for a in apps)


def test_unknown_status_returns_422(client):
    res = client.get("/applications", params={"status": "bogus"})
    assert res.status_code == 422


# ---- Create, update, delete ----

def test_create_update_delete(client):
    # Create
    created = new_application(client)
    app_id = created["id"]
    assert created["company_name"] == "Zomato"
    assert created["status"] == "applied"
    assert created["salary_lpa"] is None
    assert created["notes"] == ""
    assert len(client.get("/applications").json()) == 13

    # Update: only the field sent changes
    res = client.put(f"/applications/{app_id}", json={"status": "interviewing"})
    assert res.status_code == 200
    updated = res.json()
    assert updated["status"] == "interviewing"
    assert updated["role"] == "Data Analyst"

    # Delete: 204 with an empty body
    res = client.delete(f"/applications/{app_id}")
    assert res.status_code == 204
    assert res.content == b""

    # Gone
    res = client.get(f"/applications/{app_id}")
    assert res.status_code == 404
    assert res.json() == {"detail": "Application not found"}
    assert len(client.get("/applications").json()) == 12


def test_create_with_all_fields(client):
    created = new_application(
        client, status="offer", salary_lpa=9.5, notes="Verbal offer received"
    )
    try:
        assert created["status"] == "offer"
        assert created["salary_lpa"] == 9.5
        assert created["notes"] == "Verbal offer received"
    finally:
        assert client.delete(f"/applications/{created['id']}").status_code == 204


# ---- Validation errors (422) ----

@pytest.mark.parametrize(
    "bad_fields",
    [
        {"role": "D"},                     # too short
        {"role": "x" * 121},               # too long
        {"status": "hired"},               # not an allowed status
        {"salary_lpa": 0},                 # must be > 0
        {"salary_lpa": -5},
        {"notes": "x" * 501},              # too long
        {"applied_on": "not-a-date"},
    ],
)
def test_create_invalid_input_returns_422(client, bad_fields):
    body = {"company_id": 1, "role": "Data Analyst", "applied_on": "2026-12-01"}
    body.update(bad_fields)
    res = client.post("/applications", json=body)
    assert res.status_code == 422
    assert len(client.get("/applications").json()) == 12  # nothing was created


def test_update_invalid_status_returns_422(client):
    res = client.put("/applications/3", json={"status": "hired"})
    assert res.status_code == 422
    assert client.get("/applications/3").json()["status"] == "interviewing"


# ---- 404 errors ----

def test_get_missing_application_returns_404(client):
    res = client.get("/applications/9999")
    assert res.status_code == 404
    assert res.json() == {"detail": "Application not found"}


def test_create_with_missing_company_returns_404(client):
    res = client.post(
        "/applications",
        json={"company_id": 99, "role": "Data Analyst", "applied_on": "2026-12-01"},
    )
    assert res.status_code == 404
    assert len(client.get("/applications").json()) == 12  # nothing was created


def test_update_missing_application_returns_404(client):
    res = client.put("/applications/9999", json={"status": "offer"})
    assert res.status_code == 404


def test_delete_missing_application_returns_404(client):
    res = client.delete("/applications/9999")
    assert res.status_code == 404


def test_follow_up_missing_application_returns_404(client):
    res = client.post("/ai/follow-up", json={"application_id": 9999, "tone": "formal"})
    assert res.status_code == 404


# ---- 409 error ----

def test_duplicate_company_name_returns_409(client):
    res = client.post("/companies", json={"name": "zomato", "city": "Delhi"})
    assert res.status_code == 409
    assert len(client.get("/companies").json()) == 5  # nothing was created


# ---- Stats ----

def test_stats(client):
    res = client.get("/stats")
    assert res.status_code == 200
    assert res.json() == {
        "total": 12,
        "by_status": {"applied": 4, "interviewing": 3, "offer": 2, "rejected": 3},
        "per_company": [
            {"company": "Postman", "applications": 3},
            {"company": "Swiggy", "applications": 3},
            {"company": "Freshworks", "applications": 2},
            {"company": "Razorpay", "applications": 2},
            {"company": "Zomato", "applications": 2},
        ],
        "avg_offer_lpa": 7.25,
    }


# ---- Template follow-up ----

def test_follow_up_friendly_template(client):
    res = client.post("/ai/follow-up", json={"application_id": 3, "tone": "friendly"})
    assert res.status_code == 200
    data = res.json()
    assert data["application_id"] == 3
    assert data["source"] == "template"
    assert data["draft"].startswith("Hi team at Razorpay,")
    assert "Full Stack Developer" in data["draft"]
    assert "10 Nov 2026" in data["draft"]
    assert "Thanks a lot," in data["draft"]


def test_follow_up_formal_template(client):
    res = client.post("/ai/follow-up", json={"application_id": 3, "tone": "formal"})
    assert res.status_code == 200
    data = res.json()
    assert data["source"] == "template"
    assert data["draft"].startswith("Dear Hiring Team at Razorpay,")
    assert "Yours sincerely," in data["draft"]

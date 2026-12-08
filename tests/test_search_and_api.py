from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import search

client = TestClient(app)

SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "Senior Backend Engineer",
        "company": "Orbit Retail",
        "city": "PUNE",
        "experience": "3-5 years",
        "posted_on": "2026-11-20",
        "url": "https://x/2",
    },
    {
        "id": "3",
        "title": "Junior Data Analyst",
        "company": "Lotus Health",
        "city": "Pune",
        "experience": "Fresher",
        "posted_on": "2026-11-18",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1?utm_source=feed",
    },
    {
        "id": "5",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "Bengaluru",
        "experience": "0-1 years",
        "posted_on": "invalid-date",
        "url": "https://x/5",
    },
]


def test_search_by_city_normalizes_and_ignores_case():
    results = search(SAMPLE_JOBS, city="Bangalore")
    assert [r["id"] for r in results] == ["1", "5"]
    assert all(r["city"] == "Bengaluru" for r in results)


def test_search_by_role():
    results = search(SAMPLE_JOBS, role_contains="ANALYST")
    assert [r["id"] for r in results] == ["3", "1"]


def test_search_fresher_only_true():
    results = search(SAMPLE_JOBS, fresher_only=True)
    ids = [r["id"] for r in results]
    assert "2" not in ids
    assert ids == ["3", "1", "5"]


def test_search_fresher_only_false_includes_experienced():
    results = search(SAMPLE_JOBS, fresher_only=False)
    ids = [r["id"] for r in results]
    assert "2" in ids
    assert ids[0] == "2"


def test_search_combined_city_and_role():
    results = search(SAMPLE_JOBS, city="pune", role_contains="analyst")
    assert [r["id"] for r in results] == ["3"]
    assert results[0]["city"] == "Pune"


def test_search_sorts_newest_first_and_handles_invalid_dates():
    results = search(SAMPLE_JOBS, fresher_only=False)
    assert [r["id"] for r in results] == ["2", "3", "1", "5"]
    assert SAMPLE_JOBS[0]["city"] == "bangalore"


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_jobs_endpoint():
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    assert all(job["city"] == "Pune" for job in data)
    assert all("analyst" in job["title"].lower() for job in data)
    dates = [job["posted_on"] for job in data]
    assert dates == sorted(dates, reverse=True)


def test_jobs_endpoint_fresher_only_false():
    fresher_resp = client.get("/jobs", params={"city": "Pune", "fresher_only": True})
    all_resp = client.get("/jobs", params={"city": "Pune", "fresher_only": False})
    assert fresher_resp.status_code == 200
    assert all_resp.status_code == 200
    assert len(all_resp.json()) >= len(fresher_resp.json())

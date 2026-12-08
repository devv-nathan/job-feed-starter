import json
from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import is_fresher, normalize_city, search

client = TestClient(app)

SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "DATA ANALYST",
        "company": "Acme Labs",
        "city": "pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1?utm_source=feed",
    },
    {
        "id": "3",
        "title": "Junior Business Analyst",
        "company": "Beta Corp",
        "city": "bangalore",
        "experience": "1-3 years",
        "posted_on": "2026-11-25",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Senior Data Analyst",
        "company": "Gamma Tech",
        "city": "Pune",
        "experience": "3-5 years",
        "posted_on": "2026-11-28",
        "url": "https://x/4",
    },
]


def test_search_filters_fresher_and_sorts_newest_first():
    results = search(SAMPLE_JOBS)
    assert [r["id"] for r in results] == ["3", "1"]
    assert results[0]["city"] == "Bengaluru"


def test_search_city_alias_and_role_filter():
    results = search(SAMPLE_JOBS, city="  Bangalore ", role_contains="analyst")
    assert len(results) == 1
    assert results[0]["id"] == "3"


def test_search_includes_senior_when_fresher_only_false():
    results = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=False)
    assert [r["id"] for r in results] == ["4", "1"]


def test_search_handles_blank_filters_and_empty_input():
    assert search([]) == []
    assert len(search(SAMPLE_JOBS, city="   ", role_contains="")) == 2


def test_health_and_root_endpoints():
    assert client.get("/health").json() == {"status": "ok"}
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert "/jobs" in root_resp.json()["endpoints"]["jobs"]


def test_api_jobs_pune_analyst():
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0
    for job in data:
        assert job["city"] == "Pune"
        assert "analyst" in job["title"].lower()
        assert is_fresher(job)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)


def test_api_jobs_city_alias_and_fresher_toggle():
    bangalore = client.get("/jobs", params={"city": "bangalore"}).json()
    bengaluru = client.get("/jobs", params={"city": "Bengaluru"}).json()
    assert bangalore == bengaluru
    assert len(bangalore) > 0

    fresher = client.get("/jobs").json()
    all_jobs = client.get("/jobs", params={"fresher_only": "false"}).json()
    assert len(all_jobs) > len(fresher)
    keys = {(j["company"].lower(), j["title"].lower(), normalize_city(j["city"]).lower()) for j in all_jobs}
    assert len(keys) == len(all_jobs)


def test_api_jobs_empty_match_and_validation_error():
    empty_resp = client.get("/jobs", params={"city": "Atlantis"})
    assert empty_resp.status_code == 200
    assert empty_resp.json() == []

    bad_resp = client.get("/jobs", params={"fresher_only": "notabool"})
    assert bad_resp.status_code == 422


def test_api_error_handling_for_missing_or_invalid_data(monkeypatch, tmp_path):
    monkeypatch.setenv("JOBS_DATA_PATH", str(tmp_path / "missing.json"))
    resp_missing = client.get("/jobs")
    assert resp_missing.status_code == 503

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not valid json", encoding="utf-8")
    monkeypatch.setenv("JOBS_DATA_PATH", str(bad_json))
    resp_bad = client.get("/jobs")
    assert resp_bad.status_code == 500

    wrong_type = tmp_path / "obj.json"
    wrong_type.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
    monkeypatch.setenv("JOBS_DATA_PATH", str(wrong_type))
    resp_wrong = client.get("/jobs")
    assert resp_wrong.status_code == 500

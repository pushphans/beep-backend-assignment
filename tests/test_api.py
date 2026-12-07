import pytest
from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


def test_root_redirects_to_swagger_docs(client):
    redirect = client.get("/", follow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == "/docs"

    docs = client.get("/", follow_redirects=True)
    assert docs.status_code == 200
    assert docs.url.path == "/docs"
    assert "Swagger UI" in docs.text


def test_jobs_default_feed(client):
    response = client.get("/jobs")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    jobs = response.json()
    assert jobs and all(is_fresher(job) for job in jobs)
    dates = [job["posted_on"] for job in jobs]
    assert dates == sorted(dates, reverse=True)
    assert client.get("/jobs?city=&q=%20").json() == jobs


def test_jobs_matches_city_alias(client):
    response = client.get("/jobs", params={"city": " BANGALORE "})
    assert response.status_code == 200
    jobs = response.json()
    assert jobs and all(job["city"] == "Bengaluru" for job in jobs)


def test_jobs_combines_title_city_and_experience_filters(client):
    title_response = client.get("/jobs", params={"q": " ANALYST "})
    assert title_response.status_code == 200
    title_matches = title_response.json()
    assert title_matches and all("analyst" in job["title"].casefold() for job in title_matches)

    params = {"city": "Pune", "q": "Analyst"}
    fresher_matches = [job for job in title_matches if job["city"] == "Pune"]
    assert fresher_matches
    assert client.get("/jobs", params=params).json() == fresher_matches

    response = client.get("/jobs", params=dict(params, fresher_only="false"))
    assert response.status_code == 200
    jobs = response.json()
    assert all(job["city"] == "Pune" and "analyst" in job["title"].casefold() for job in jobs)
    assert any(not is_fresher(job) for job in jobs)
    dates = [job["posted_on"] for job in jobs]
    assert dates == sorted(dates, reverse=True)


def test_jobs_returns_empty_array_when_no_listing_matches(client):
    response = client.get("/jobs", params={"city": "Pune", "q": "no-such-job"})
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("value", ["maybe", ""])
def test_jobs_rejects_invalid_fresher_only_values(client, value):
    response = client.get("/jobs", params={"fresher_only": value})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "fresher_only"]

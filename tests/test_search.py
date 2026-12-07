import pytest

from jobfeed.feed import search


@pytest.fixture
def jobs():
    return [
        {"id": "pune-analyst", "company": "Acme", "title": "Data Analyst",
         "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
        {"id": "bengaluru-analyst", "company": "Acme", "title": "Data Analyst",
         "city": "Bengaluru", "experience": "Internship", "posted_on": "2026-11-03"},
        {"id": "pune-designer", "company": "Acme", "title": "Designer",
         "city": "Pune", "experience": "1-3 years", "posted_on": "2026-11-04"},
        {"id": "senior-analyst", "company": "Acme", "title": "Senior Analyst",
         "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-05"},
    ]


@pytest.mark.parametrize(
    ("filters", "expected_ids"),
    [
        ({}, ["pune-designer", "bengaluru-analyst", "pune-analyst"]),
        ({"city": " PUNE "}, ["pune-designer", "pune-analyst"]),
        ({"city": "BANGALORE"}, ["bengaluru-analyst"]),
        ({"role_contains": " ANALYST "}, ["bengaluru-analyst", "pune-analyst"]),
        ({"city": "Pune", "role_contains": "analyst"}, ["pune-analyst"]),
        ({"fresher_only": False},
         ["senior-analyst", "pune-designer", "bengaluru-analyst", "pune-analyst"]),
        ({"city": "Pune", "role_contains": "analyst", "fresher_only": False},
         ["senior-analyst", "pune-analyst"]),
        ({"city": "Pune", "role_contains": "engineer"}, []),
    ],
)
def test_search_filters_and_sort_order(jobs, filters, expected_ids):
    assert [job["id"] for job in search(jobs, **filters)] == expected_ids


@pytest.mark.parametrize("fresher_only", [True, False])
def test_search_normalizes_and_deduplicates_without_mutating_jobs(jobs, fresher_only):
    jobs.append(dict(jobs[0], id="duplicate", title="DATA ANALYST", city="pune"))

    matches = search(jobs, city="Pune", role_contains="data", fresher_only=fresher_only)

    assert matches == [dict(jobs[0], city="Pune")]
    assert jobs[0]["city"] == "PUNE"


def test_search_finds_eligible_job_after_senior_duplicate(jobs):
    fresher = jobs[0]
    senior = dict(fresher, id="senior-duplicate", experience="5+ years")
    results = search(iter([senior, fresher]), city="Pune", role_contains="analyst")

    assert results == [dict(fresher, city="Pune")]
    assert search([senior, fresher], fresher_only=False) == [dict(senior, city="Pune")]


def test_search_treats_blank_filters_as_omitted(jobs):
    assert search(jobs, city="  ", role_contains="\t") == search(jobs)


def test_search_accepts_an_empty_feed():
    assert search([], city="Pune", role_contains="analyst") == []

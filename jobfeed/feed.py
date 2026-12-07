"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums), default=None)

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    eligible_jobs = (job for job in jobs if is_fresher(job))
    return [dict(job, city=normalize_city(job["city"])) for job in dedupe(eligible_jobs)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter by city and title and return matching jobs newest first."""
    if fresher_only:
        feed = fresher_feed(jobs)
    else:
        feed = [dict(job, city=normalize_city(job["city"])) for job in dedupe(jobs)]

    city = normalize_city(city) if city else None
    role = role_contains.strip().casefold() if role_contains else None
    matches = (
        job for job in feed
        if (not city or job["city"] == city)
        and (not role or role in job["title"].casefold())
    )
    return sorted(matches, key=lambda job: job.get("posted_on", ""), reverse=True)

"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)


def normalize_city(city):
    c = " ".join(city.split())  # strip and collapse inner whitespace
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None  # first number is the lower bound


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _dedupe_key(job):
    return (
        " ".join(job["company"].split()).casefold(),
        " ".join(job["title"].split()).casefold(),
        normalize_city(job["city"]).casefold(),
    )


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case).

    The url is not part of the key, so tracking params (?utm_source=...) never
    make a duplicate look different. The first listing wins.
    """
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and sort jobs. Newest first.

    city: matched after normalisation, so "bangalore", "Bengaluru" and "BANGALORE" all work.
    role_contains: case-insensitive substring of the title.
    fresher_only: keep only posts that accept 0 or 1 years (default).
    """
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if fresher_only:
        out = [j for j in out if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        out = [j for j in out if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        needle = " ".join(role_contains.split()).casefold()
        out = [j for j in out if needle in " ".join(j["title"].split()).casefold()]
    # Sort by id first, then stable-sort by date desc, so ties are deterministic.
    out.sort(key=lambda j: j.get("id", ""))
    out.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return out

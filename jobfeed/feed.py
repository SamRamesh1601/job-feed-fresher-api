"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path=None):
    with open(path or DEFAULT_PATH) as f:
        return json.load(f)


def _clean(text):
    """Lower-case, trim and collapse inner whitespace. Used for comparisons."""
    return re.sub(r"\s+", " ", (text or "")).strip().casefold()


def normalize_city(city):
    c = _clean(city)
    return CITY_ALIASES.get(c, c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case)."""
    seen, out = set(), []
    for j in jobs:
        k = (_clean(j["company"]), _clean(j["title"]), normalize_city(j["city"]).casefold())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and/or title text. Returns a new list, newest first.

    - city: matched after normalisation, so 'bangalore' finds 'Bengaluru' posts.
    - role_contains: case-insensitive substring match on the title.
    - fresher_only: when True (default) only fresher-friendly posts are kept.
    Posts are cleaned and de-duplicated either way.
    """
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if fresher_only:
        out = [j for j in out if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        needle = _clean(role_contains)
        out = [j for j in out if needle in _clean(j["title"])]
    # newest first; id breaks ties so the order is stable. Two sorts avoid string tricks on dates.
    out.sort(key=lambda j: j.get("id", ""))
    out.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return out

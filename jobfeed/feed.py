"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
from datetime import date
import json, re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"ref", "source", "fbclid", "gclid", "yclid", "msclkid", "mc_cid", "mc_eid", "trk"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip().lower()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _clean_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    kept = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS
    ]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, urlencode(kept), ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j.get("company", "").strip().lower(),
            j.get("title", "").strip().lower(),
            j.get("city", "").strip().lower(),
            _clean_url(j.get("url", "")),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def _parse_date(value):
    if not value or not isinstance(value, str):
        return date.min
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return date.min

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, deduplicate, normalize, and sort jobs newest first."""
    target_city = normalize_city(city) if city and city.strip() else None
    keyword = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    results = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        normalized_city = normalize_city(j.get("city", ""))
        if target_city and normalized_city != target_city:
            continue
        if keyword and keyword not in j.get("title", "").lower():
            continue
        results.append(dict(j, city=normalized_city))

    results.sort(key=lambda j: _parse_date(j.get("posted_on")), reverse=True)
    return results

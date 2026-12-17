"""Liveness-check every evidence URL in the library guides.

This is how the sample guidance is validated against real sources: every
docs-supported claim must link to an official page that actually resolves.

Not every non-200 means a dead link. Several official sites (Meta, Salesforce,
LinkedIn, Discord support, GitLab) answer datacenter HTTP clients with
400/401/403 while serving real browsers normally - bot and login gates, not
staleness. So results are classified:

  OK          page resolves (< 400 after redirects)
  REFUSED     400/401/403 - cannot judge from a script; verify in a browser
  SERVER-ERR  5xx - usually transient; re-run later
  DEAD        404/410, or the host could not be reached at all

Only DEAD links fail the run (exit 1). REFUSED and SERVER-ERR are listed for
manual follow-up.

A live link is not the same as a current one, so the run also reports library
freshness from each guide's last_validated date. Pass --max-age-days N to make
the run fail when any guide has gone longer than N days without re-validation;
that is the hook for a scheduled freshness check.

Each unique URL is fetched once, concurrently; guides frequently cite the same
page in several evidence entries, so a serial per-entry check both wastes time
and multiplies load on the provider's docs site. Output stays per guide entry
so a failure is traceable to the claim that cites it.
"""
import argparse
import datetime
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
REFUSED = {400, 401, 403}
MAX_WORKERS = 8


def collect_entries():
    """(slug, url) pairs in deterministic guide order."""
    entries = []
    for f in sorted(Path("guides").glob("*.json")):
        g = json.loads(f.read_text())
        for ev in g["evidence"]:
            entries.append((g["slug"], ev["source"]))
    return entries


def check(url):
    try:
        r = httpx.get(url, headers=UA, timeout=25, follow_redirects=True)
        return r.status_code
    except Exception:
        return None


def collect_ages(today):
    """(age_in_days, slug, last_validated) for every guide, oldest first."""
    ages = []
    for f in sorted(Path("guides").glob("*.json")):
        g = json.loads(f.read_text())
        validated = datetime.date.fromisoformat(g["last_validated"])
        ages.append(((today - validated).days, g["slug"], validated.isoformat()))
    return sorted(ages, reverse=True)


def report_freshness(today, max_age_days):
    ages = collect_ages(today)
    if not ages:
        return 0
    median = ages[len(ages) // 2][0]
    oldest = ", ".join(f"{slug} {age}d" for age, slug, _ in ages[:5])
    print(f"\nlibrary freshness (last_validated, as of {today.isoformat()}):")
    print(f"  oldest 5: {oldest}")
    print(f"  median {median}d, oldest {ages[0][0]}d, newest {ages[-1][0]}d across {len(ages)} guides")
    if max_age_days:
        stale = [(age, slug, date) for age, slug, date in ages if age > max_age_days]
        if stale:
            print(f"  STALE: {len(stale)} guide(s) older than {max_age_days}d - re-validate:")
            for age, slug, date in stale:
                print(f"    {slug} {age}d ({date})")
            return len(stale)
        print(f"  all guides validated within {max_age_days}d")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max-age-days", type=int, default=0,
                        help="fail the run when any guide's last_validated is older than this many days (0 = report only)")
    args = parser.parse_args()

    entries = collect_entries()
    unique_urls = sorted({url for _, url in entries})
    started = time.time()

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results = dict(zip(unique_urls, pool.map(check, unique_urls)))

    dead, refused, server_err = [], [], []
    for slug, url in entries:
        code = results[url]
        if code is not None and code < 400:
            print(f"OK         [{slug}] {code} {url}")
        elif code in REFUSED:
            print(f"REFUSED    [{slug}] {code} {url} (bot/login gate - verify in a browser)")
            refused.append(url)
        elif code is not None and code >= 500:
            print(f"SERVER-ERR [{slug}] {code} {url} (likely transient - re-run)")
            server_err.append(url)
        else:
            print(f"DEAD       [{slug}] {code or 'UNREACHABLE'} {url}")
            dead.append(url)

    elapsed = time.time() - started
    print(f"\n{len(dead)} dead, {len(refused)} refused (manual browser check), {len(server_err)} server errors (re-run)")
    print(f"checked {len(unique_urls)} unique URLs across {len(entries)} evidence entries in {elapsed:.1f}s")

    stale = report_freshness(datetime.date.today(), args.max_age_days)
    sys.exit(1 if dead or stale else 0)


if __name__ == "__main__":
    main()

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

Each unique URL is fetched once, concurrently; guides frequently cite the same
page in several evidence entries, so a serial per-entry check both wastes time
and multiplies load on the provider's docs site. Output stays per guide entry
so a failure is traceable to the claim that cites it.
"""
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


def main():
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
    sys.exit(1 if dead else 0)


if __name__ == "__main__":
    main()

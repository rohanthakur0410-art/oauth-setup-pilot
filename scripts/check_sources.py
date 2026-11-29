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
"""
import json
import sys
from pathlib import Path

import httpx

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
REFUSED = {400, 401, 403}

dead, refused, server_err = [], [], []
for f in sorted(Path("guides").glob("*.json")):
    g = json.loads(f.read_text())
    for ev in g["evidence"]:
        url = ev["source"]
        try:
            r = httpx.get(url, headers=UA, timeout=25, follow_redirects=True)
            code = r.status_code
        except Exception:
            code = None
        if code is not None and code < 400:
            print(f"OK         [{g['slug']}] {code} {url}")
        elif code in REFUSED:
            print(f"REFUSED    [{g['slug']}] {code} {url} (bot/login gate - verify in a browser)")
            refused.append(url)
        elif code is not None and code >= 500:
            print(f"SERVER-ERR [{g['slug']}] {code} {url} (likely transient - re-run)")
            server_err.append(url)
        else:
            print(f"DEAD       [{g['slug']}] {code or 'UNREACHABLE'} {url}")
            dead.append(url)

print(f"\n{len(dead)} dead, {len(refused)} refused (manual browser check), {len(server_err)} server errors (re-run)")
sys.exit(1 if dead else 0)

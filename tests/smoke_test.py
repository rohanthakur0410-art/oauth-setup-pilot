"""Smoke tests that need no LLM key: schema, templates, routes, search/fetch helpers."""
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app, load_library, guide_freshness, FRESH_DAYS
from app.agent import _DDGParser, _TextExtractor, _is_public_url, _sanitize_site

REQUIRED = {"slug", "app_name", "developer_console", "difficulty", "setup_time",
            "approval", "summary", "steps", "requirements", "nuances",
            "agent_can_do", "human_must_do", "evidence"}

REQUIREMENTS = {"required", "conditional", "optional", "not-required", "unknown"}
WAIT_BASIS = {"documented", "estimate", "unknown", "none"}

def test_guides_schema():
    for g in load_library():
        missing = REQUIRED - g.keys()
        assert not missing, f"{g.get('slug')}: missing {missing}"
        assert g["difficulty"] in ("easy", "medium", "hard")
        assert g["evidence"], f"{g['slug']}: no evidence"
        for ev in g["evidence"]:
            assert ev["source"].startswith("http"), ev
            assert ev["status"] in ("docs-supported", "tested", "reachability")
        # Vocabulary the renderer and the README legend rely on.
        ap = g["approval"]
        assert ap.get("requirement") in REQUIREMENTS, f"{g['slug']}: approval.requirement {ap.get('requirement')!r}"
        assert ap.get("wait_basis") in WAIT_BASIS, f"{g['slug']}: approval.wait_basis {ap.get('wait_basis')!r}"
        assert isinstance(ap.get("required"), bool), f"{g['slug']}: approval.required must be true/false"
        assert g["setup_time"] and g["difficulty_reason"], f"{g['slug']}: empty setup_time or difficulty_reason"
        datetime.date.fromisoformat(g["last_validated"])  # raises on a malformed date
        # Every step citation must also be an evidence entry: scripts/check_sources.py
        # only liveness-checks evidence URLs, so a step citing a page that is not in
        # evidence gets no liveness coverage and no documented claim behind it.
        sources = {ev["source"] for ev in g["evidence"]}
        for st in g["steps"]:
            assert st.get("title") and st.get("detail"), f"{g['slug']}: incomplete step"
            assert st.get("source"), (
                f"{g['slug']}: step has no source: {st.get('title')}")
            assert st["source"] in sources, (
                f"{g['slug']}: step cites a page that is not in evidence: {st['source']}")
    print("guides schema OK")

def test_library_consistency():
    """Docs are hand-edited on every guide day, so they drift from guides/:
    the README table once lost its alphabetical order and WALKTHROUGH.md still
    claimed 26 guides when the library had 30. Every stated guide count and
    the README library table must match the guides/ directory exactly."""
    root = Path(__file__).resolve().parent.parent
    guides = [json.loads(f.read_text()) for f in sorted((root / "guides").glob("*.json"))]
    count = len(guides)
    assert count == len({g["slug"] for g in guides}), "duplicate guide slugs"

    readme = (root / "README.md").read_text()
    rows = re.findall(r"^\| \[([^\]]+)\]\(guides/([a-z0-9-]+)\.json\)", readme, re.M)
    assert len(rows) == count, f"README table has {len(rows)} rows for {count} guides"
    assert [s for _, s in rows] == sorted(g["slug"] for g in guides), \
        "README table rows do not match guides/ (missing, extra or out of order)"
    names = [n for n, _ in rows]
    assert names == sorted(names, key=str.lower), "README table is not alphabetical by app name"

    stated = re.compile(r"(\d+)[ -](?:ready guides|source-validated (?:setup )?guides|library guides)")
    for doc in ("README.md", "WALKTHROUGH.md"):
        for n in stated.findall((root / doc).read_text()):
            assert int(n) == count, f"{doc} says {n} guides, the library has {count}"
    print("library consistency OK")

def test_freshness():
    """Freshness is a visible claim on every row, so it needs its own check."""
    today = datetime.date.today()
    assert guide_freshness(today.isoformat())["stale"] is False
    assert guide_freshness((today - datetime.timedelta(days=FRESH_DAYS - 1)).isoformat())["stale"] is False
    assert guide_freshness((today - datetime.timedelta(days=FRESH_DAYS)).isoformat())["stale"] is True
    assert guide_freshness(None)["short"] == "unknown"
    assert guide_freshness("not-a-date")["stale"] is True
    fresh = guide_freshness((today - datetime.timedelta(days=1)).isoformat())
    assert fresh["short"] == "1d" and fresh["long"] == "1 day ago", fresh
    print("freshness OK")


def test_freshness_rendered():
    """The library table and guide pages must actually show the freshness."""
    c = TestClient(app)
    lib = c.get("/")
    assert lib.status_code == 200
    assert 'data-label="sources"' in lib.text, "library table lost its sources column"
    assert "freshbadge" in lib.text, "library table does not render the freshness badge"
    guide = c.get("/guides/canva")
    assert guide.status_code == 200
    assert "source-validated" in guide.text
    print("freshness rendered OK")


def test_library_stats():
    """The landing page states the library's freshness in one line; it must be true."""
    c = TestClient(app)
    lib = c.get("/")
    assert lib.status_code == 200
    guides = load_library()
    ages = [guide_freshness(g.get("last_validated"))["days"] for g in guides]
    ages = [a for a in ages if a is not None]
    assert f"{len(guides)} guides" in lib.text, "library count missing from the stats line"
    assert f"oldest sources re-read {max(ages)} days ago" in lib.text, "oldest age wrong"
    stale = sum(1 for g in guides if guide_freshness(g.get("last_validated"))["stale"])
    if stale:
        assert f"{stale} with sources past 60 days" in lib.text
    else:
        assert "none past 60 days" in lib.text
    print("library stats OK")


def test_parsers():
    lp = _DDGParser()
    lp.feed('<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fdocs">x</a>')
    assert lp.results == ["https://example.com/docs"], lp.results
    te = _TextExtractor()
    te.feed("<html><script>bad()</script><body><p>Hello <b>world</b></p></body></html>")
    assert "Hello world" in te.text() and "bad()" not in te.text()
    print("parsers OK")

def test_routes():
    c = TestClient(app)
    r = c.get("/")
    assert r.status_code == 200 and "rated guides" in r.text
    r = c.get("/guides/github")
    assert r.status_code == 200 and "OAuth apps" in r.text
    r = c.get("/guides/does-not-exist")
    assert r.status_code == 404
    r = c.get("/healthz")
    assert r.status_code == 200 and r.json()["ok"]
    r = c.post("/api/generate", json={"query": ""})
    assert r.status_code == 400
    r = c.get("/guides/github/export")
    assert r.status_code == 200 and "# GitHub" in r.text and "## Evidence" in r.text
    assert "attachment" in r.headers.get("content-disposition", "")
    print("routes OK")

def test_ssrf_guard():
    assert not _is_public_url("http://localhost:8000/")
    assert not _is_public_url("http://127.0.0.1/")
    assert not _is_public_url("http://169.254.169.254/latest/meta-data")
    assert not _is_public_url("http://10.0.0.5/internal")
    assert not _is_public_url("http://192.168.1.1/")
    assert not _is_public_url("ftp://example.com/")
    assert not _is_public_url("file:///etc/passwd")
    assert _is_public_url("https://docs.github.com/")
    print("ssrf guard OK")

def test_url_sanitizer():
    assert _sanitize_site("https://figma.com/apps?token=secret123#frag") == "https://figma.com"
    assert _sanitize_site("https://app.io/abc123token") == "https://app.io"  # path can carry secrets; dropped
    assert _sanitize_site("figma.com?api_key=xyz") == "https://figma.com"
    assert _sanitize_site("https://example.com") == "https://example.com"
    for bad in ("https://user:pass@example.com/", "ftp://example.com"):
        try:
            _sanitize_site(bad)
            raise AssertionError(f"should have rejected {bad}")
        except ValueError:
            pass
    print("url sanitizer OK")


def test_error_paths():
    """Error paths must return safe client-facing JSON. Regression: a logging
    NameError in the 500 handler once crashed the handler itself, dropping the
    connection instead of showing the safe message."""
    import app.main as M
    c = TestClient(M.app)
    orig = M.investigate
    try:
        M.investigate = lambda q: (_ for _ in ()).throw(ValueError("boom-internal"))
        r = c.post("/api/generate", json={"query": "zzfakeapp"})
        assert r.status_code == 500 and r.json()["error"] == "Couldn't generate the guide right now. Please try again.", (r.status_code, r.text)
        M.investigate = lambda q: (_ for _ in ()).throw(RuntimeError("LLM_UNAVAILABLE"))
        r = c.post("/api/generate", json={"query": "zzfakeapp"})
        assert r.status_code == 503 and r.json()["error"] == "Couldn't generate the guide right now. Please try again.", (r.status_code, r.text)
        M.investigate = lambda q: (_ for _ in ()).throw(RuntimeError("Could not identify an official website matching 'zzfakeapp'."))
        r = c.post("/api/generate", json={"query": "zzfakeapp"})
        assert r.status_code == 503 and "official website" in r.json()["error"], (r.status_code, r.text)
    finally:
        M.investigate = orig
    print("error paths OK")

if __name__ == "__main__":
    test_ssrf_guard()
    test_url_sanitizer()
    test_guides_schema()
    test_library_consistency()
    test_freshness()
    test_freshness_rendered()
    test_library_stats()
    test_parsers()
    test_routes()
    test_error_paths()
    print("ALL SMOKE TESTS PASSED")

# --- honesty guard: thin corpus cannot establish "no approval" or a time ---
def test_honesty_guard():
    from app.agent import _honesty_guard
    # Thin corpus, model claimed easy/no-approval/15min: must be coerced.
    g = {"difficulty": "easy", "difficulty_reason": "x", "setup_time": "~15 minutes",
         "approval": {"required": False, "kind": "none", "wait": "none"}}
    _honesty_guard(g, {"https://example.com/docs": "You can register an app in your account settings."})
    assert g["approval"]["required"] is None, "false approval must become unknown on thin corpus"
    assert g["approval"]["wait"] == "unknown"
    assert g["setup_time"] == "unknown", "unstated time must become unknown"
    assert g["difficulty"] == "unknown", "easy cannot stand without approval facts"
    assert any("absence" in u for u in g["uncertainties"])
    # Rich corpus with explicit review language: claims must survive.
    rich = "The review process. " * 10 + "Approval takes 3-5 business days."
    g2 = {"difficulty": "easy", "difficulty_reason": "x", "setup_time": "~15 minutes",
          "approval": {"required": False, "kind": "none", "wait": "none"}}
    _honesty_guard(g2, {"https://example.com/docs": rich})
    assert g2["approval"]["required"] is False, "grounded claims must survive"
    print("honesty guard OK")

test_honesty_guard()

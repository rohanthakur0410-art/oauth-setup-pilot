# OAuth Setup Pilot

Built for the Composio APM Integrations take-home assignment.

**The problem:** a developer building an AI agent needs their users to connect third-party apps. Before launch, they must register an OAuth app with each provider and sometimes get it approved. Today that means piecing together documentation, unfamiliar consoles, and provider emails - with no reliable way to know if setup takes an hour or weeks.

**What this is:** a small web app that answers three questions for any OAuth provider - *where do I start, what will it cost me in time and effort, and what can block me?* It ships with a library of source-validated guides and can investigate an unfamiliar app live: submit a name or website and an agent searches official documentation, fetches it, drafts a guide, and shows its evidence and uncertainties.

## Links

- Live demo (Render free plan): https://oauth-setup-pilot.onrender.com
- Source repository: https://github.com/rohanthakur0410-art/oauth-setup-pilot

## Library

34 source-validated setup guides. Approval is rated separately from difficulty: `not-required` means no review at any tier, `optional` means a review only for an optional listing, `conditional` means a review gates some scale or distribution path. Wait is the documented review wait, or `undocumented`/`none` where the provider does not commit to one.

| App | Difficulty | Approval | Wait |
| --- | --- | --- | --- |
| [Airtable](guides/airtable.json) | easy | not-required | none - self-serve registration, no review at any point |
| [Apple](guides/apple.json) | medium | not-required | no review; self-serve once enrolled |
| [Asana](guides/asana.json) | medium | conditional | none to build or share with your workspaces; directory listing aims for an initial response within a week (longer with app components) |
| [Atlassian](guides/atlassian.json) | medium | conditional | creation and link-sharing self-serve; Marketplace listing approval 10-15 business days documented |
| [Auth0](guides/auth0.json) | easy | not-required | no review at any tier; plan limits are commercial |
| [Box](guides/box.json) | easy | optional | none to build or run; Box Integrations listing reviewed with no published timeline |
| [DigitalOcean](guides/digitalocean.json) | easy | not-required | no review; public clients can register programmatically with no console visit |
| [Discord](guides/discord.json) | easy | conditional | no review to register; scale-gate timelines undocumented |
| [Dropbox](guides/dropbox.json) | easy | conditional | creation self-serve; production review timeline undocumented, with a 2-week application deadline after 50 linked users |
| [Figma](guides/figma.json) | medium | conditional | none private; undocumented for public |
| [GitHub](guides/github.json) | easy | not-required | none |
| [GitLab](guides/gitlab.json) | easy | not-required | none |
| [Google APIs](guides/google.json) | medium | conditional | minutes to several weeks, scope-dependent |
| [HubSpot](guides/hubspot.json) | medium | conditional | 10 business days to ~60 days if listed |
| [Linear](guides/linear.json) | easy | optional | none for public installs; undocumented for directory listing |
| [LinkedIn](guides/linkedin.json) | medium | conditional | Page admin verification documented at 30 days; LinkedIn product approvals undocumented (restricted APIs: no fixed timeline) |
| [Meta](guides/meta.json) | medium | conditional | creation self-serve; App Review decision documented within a week of submission |
| [Microsoft Entra](guides/microsoft.json) | easy | conditional | registration self-serve; publisher verification 'in minutes' once prerequisites met, prerequisite timeline undocumented |
| [monday.com](guides/monday.json) | medium | optional | none to build or share an app link; marketplace listing gets an initial response within 72 business hours |
| [Notion](guides/notion.json) | easy | optional | none for OAuth; 5-10 business days if listed |
| [Okta](guides/okta.json) | medium | optional | no review to build; optional OIN listing gets a per-submission expected review date in the confirmation email |
| [PayPal](guides/paypal.json) | easy | conditional | live registration required; post-registration review documented at 24-72 hours (Merchant APIs), silence means pass |
| [Salesforce](guides/salesforce.json) | medium | conditional | creation self-serve; AgentExchange security review ~4-6 weeks initial by documented estimates; partner onboarding timeline undocumented |
| [Sentry](guides/sentry.json) | medium | optional | none for internal or self-org public integrations; publication review typically 4-5 weeks |
| [Shopify](guides/shopify.json) | medium | conditional | none for dev stores; weeks for public |
| [Slack](guides/slack.json) | medium | conditional | up to 10 business days + up to 10 weeks if listed |
| [Spotify](guides/spotify.json) | easy | conditional | creation self-serve; extended-quota review documented at up to six weeks (organizations only) |
| [Square](guides/square.json) | easy | optional | no review to connect sellers; marketplace listing via selective partner program, timeline undocumented |
| [Stripe](guides/stripe.json) | easy | conditional | no separate Connect OAuth review documented; marketplace feedback in 4 business days |
| [Supabase](guides/supabase.json) | easy | optional | none for the app; undocumented if you want the Install button |
| [Twitch](guides/twitch.json) | easy | not-required | no review at all; 2FA on the account is the only prerequisite |
| [Vercel](guides/vercel.json) | medium | conditional | none to share community installs; undocumented for listing |
| [Xero](guides/xero.json) | easy | conditional | creation self-serve; certification review timeline undocumented |
| [Zoom](guides/zoom.json) | medium | conditional | private/beta/internal apps need no review; public/unlisted review response documented within 5 business days |

## Quickstart (local)

```bash
pip install -r requirements.txt

# Required for live guide generation (library works without it):
export GEMINI_API_KEY=...        # free-tier key from Google AI Studio
# optional:
export LLM_PROVIDER=gemini       # gemini (default) | openai | groq
export GEMINI_MODEL=gemini-3.8-flash
export GEMINI_MODEL_FALLBACKS=gemini-3.6-flash,gemini-3.5-flash   # tried in order on 429/5xx/timeout/empty
# to run on Groq's free tier instead:
# export LLM_PROVIDER=groq
# export OPENAI_API_KEY=...            # Groq API key (console.groq.com)
# export OPENAI_MODEL=openai/gpt-oss-120b
export BRAVE_API_KEY=...         # recommended: reliable search from datacenter IPs

uvicorn app.main:app --reload --port 8000
# open http://localhost:8000
```

Run the checks:

```bash
python3 tests/smoke_test.py        # schema, parsers, routes - no keys needed
python3 scripts/check_sources.py   # liveness-checks every evidence URL in the library
python3 scripts/check_sources.py --max-age-days 120   # also fails if a guide has gone 120 days without re-validation
```

## Adding a library guide

A guide is three edits that have to land together, because `tests/smoke_test.py` checks that they agree:

1. `guides/<slug>.json` - the guide itself, with a `source` on every step and every source also listed in `evidence`.
2. `README.md` - the library count, the table row in alphabetical order, and the one-line entry in the difficulty-rubric paragraph.
3. `WALKTHROUGH.md` - the guide counts in the prose.

Land all three in a single commit; a squash-merged pull request is the simplest way. Pushing them as three separate commits leaves CI failing in between, because the consistency test compares the docs against `guides/` on every commit - which is the test doing its job, not a flaky build.

The link check also prints library freshness from each guide's `last_validated` date - oldest guides, median age, and (with `--max-age-days`) the ones that have gone stale - because a URL that still resolves is not the same as a claim that is still current.

## Deploy (Render, free plan)

`render.yaml` is a blueprint for a free Render web service (Python, `uvicorn app.main:app`), and the demo is deployed from it at the link above ($0/month free instance - watch the dashboard default, which preselects a paid plan). Set `GEMINI_API_KEY` (and optionally `BRAVE_API_KEY`) in the Render dashboard - never in the repo. Free-plan caveats: the service spins down after 15 idle minutes (about a minute to spin back up) and generated guides are cached on an ephemeral filesystem, so they vanish on restart. The pre-built library lives in the repo and is unaffected.

## Key decisions

1. **Evidence-first guides.** Every claim in a guide carries a source URL and a status: `docs-supported` (stated on the linked official page) or `tested` (we attempted it, e.g. an unauthenticated console reachability check). Anything not verified is listed under *Uncertainties* - never silently asserted. The library guides were hand-validated against the cited official docs on 2026-10-20, and `scripts/check_sources.py` re-verifies that every source URL is live.
2. **Anti-hallucination post-validation.** The generation agent is instructed to cite only pages it was shown, and the code enforces it: any model-cited URL that was not actually fetched is dropped from evidence and recorded as an uncertainty. Console URLs produced by the model get a live unauthenticated reachability check.
3. **Pluggable LLM and search.** `LLM_PROVIDER=gemini|openai|groq`; default model `gemini-3.8-flash` (listed as a current model on the official models page). Each request rides a fallback chain - `GEMINI_MODEL`, then `GEMINI_MODEL_FALLBACKS` - because availability flaps per model within minutes; 429 (rate limit), 5xx, timeouts and empty responses back off, retry, then move to the next model. The official Gemini API pricing page (ai.google.dev/gemini-api/docs/pricing) lists a Free Tier for the default model ("Free of charge" input), so live generation can run without billing; exact free-tier limits are shown in AI Studio. Groq is a working alternative: its docs (console.groq.com/docs/models) describe a free tier and list `openai/gpt-oss-120b` as a current production model - verified 2026-10-20 on a free-tier key, including `response_format: json_object` (its llama-3.3-70b-versatile is enterprise-gated, so the Groq default here is gpt-oss-120b).. Search uses the Brave Search API when `BRAVE_API_KEY` is set (Brave advertises a free plan of 2,000 queries/month at 1 query/second), falling back to keyless DuckDuckGo HTML plus on-site heuristics (developer/docs links discovered on the provider's own homepage). DuckDuckGo is frequently challenge-blocked from cloud IPs, which is exactly why the Brave fallback exists.
4. **Honest degradation.** Without an LLM key, live generation returns a clear 503 ("GEMINI_API_KEY is not configured") instead of faking a result. The pre-built library always works.
5. **Four independent dimensions.** Difficulty, hands-on effort, approval requirement, and external wait are separate fields, never derived from each other: `difficulty` (technical configuration complexity), `setup_time` (hands-on effort, `unknown` when undocumented - never estimated), `approval.requirement` (`required` | `conditional` | `optional` | `not-required` | `unknown`; conditional when it depends on scopes, app type, or distribution), and `approval.wait` with `approval.wait_basis` (`documented` | `estimate` | `unknown` | `none`). An app is never labeled universally approval-free when that holds only for a particular scenario.

6. **Difficulty rubric (technical complexity only).** `easy` = one short form; `medium` = several configuration surfaces but no individually hard step; `hard` = technically demanding configuration; `unknown` = the fetched documentation did not establish enough to rate it. Approval burden is rated separately (`approval.requirement`), so a provider with simple setup but a heavy review process is not "hard" to configure - it is easy/medium to configure with a conditional or required approval and its own wait. A structural guard in `app/agent.py` (`_honesty_guard`) prevents thin fetched evidence from being presented as 'no approval needed' or as a concrete setup time - unjustified categorical claims are coerced to `unknown`/`Unverified` and the guide is banner-marked as orientation, not a setup recipe. The thirty-four library apps span the space: GitHub (easy, instant), Supabase (easy, self-serve; optional Supabase-coordinated Install-button listing), Figma (medium; conditional - private apps publish instantly, public apps add a Figma review with no committed timeline), Sentry (medium; optional - internal integrations are created in Organization Settings and get an org-wide token immediately with no OAuth flow and no review, public integrations start unpublished and usable only by their own organization, and publishing to all Sentry users is a listing review that typically takes 4-5 weeks and can reject incomplete forms without review; the two token models - eight-hour installation tokens versus 30-day OAuth2 tokens - are the trap), Shopify (medium; conditional - dev-store installs are instant, public distribution adds a Shopify review with no committed timeline), monday.com (medium; optional - registration in the Developer Center is self-serve and new apps get OAuth 2.1 with mandatory PKCE and single-use rotating refresh tokens, distribution is a Share-tab app link rather than a review, and the optional marketplace listing is a four-phase review that aims to respond within 72 business hours, excludes apps built primarily on no-code or AI-generated code, and carries ongoing obligations), Notion (easy; optional listing review of 5-10 business days), Slack (medium; 10-workspace prerequisite + up to 10 weeks functional review), Google (medium; 3-5 business days sensitive-scope verification, weeks + annual third-party CASA assessment for restricted scopes), HubSpot (medium; 3-install prerequisite + up to 60 days total process), Vercel (medium; conditional - community-badge installs are immediate, marketplace listing adds a 500-install prerequisite plus an email-initiated review with a walkthrough call), Linear (easy; not-required - public installability is a form switch with no review, and the curated Integration Directory listing is optional with an undocumented timeline), Stripe (easy setup; conditional review - Connect OAuth is self-serve but not recommended for new platforms; Stripe Apps marketplace publishing has a documented 4-business-day approval-or-feedback email, separate from live-mode activation), Discord (easy; conditional - OAuth2 registration is self-serve with no review; App Verification (checklist + team-owner identity verification) gates scaling past 100 servers and App Directory discovery, and a separate Privileged Intent review applies at 10,000+ users with annual re-application, both with undocumented timelines), Microsoft Entra (easy; conditional - registration is self-serve with no review; publisher verification (free, documented as 'in minutes' once the partner-account, domain and MFA prerequisites are met) removes the unverified-publisher consent block for multitenant apps, and application/high-privilege permissions always need a tenant admin's consent), Salesforce (medium; conditional - creating an external client app in an org's Setup is self-serve with no review, while public distribution on AgentExchange (formerly AppExchange) requires partner onboarding plus a security review with documented 4-6-week initial estimates and a per-attempt fee for paid solutions), Atlassian (medium; conditional - OAuth 2.0 (3LO) apps are self-serve in the developer console and shareable by link with an unapproved-app warning, while a public Marketplace listing requires Atlassian approval documented at 10-15 business days plus security questionnaires and vulnerability scanning added in 2025), Airtable (easy; not-required - OAuth integration registration in Builder Hub is self-serve with an immediate client ID, PKCE is mandatory for every client, and the only gate on sharing is a support email, privacy policy URL and terms of service URL; the limits are on the consumer side - 20 authorizations per user per integration, 60-minute access tokens with rotating 60-day refresh tokens, and no revocation API), Asana (medium; conditional - creating an app in the developer console is self-serve with an immediate client ID and secret, distribution is a setting (specific workspaces or any workspace) rather than a review, and scopes must be registered before they can be requested; the reviewed path is the optional App Directory listing, which freezes the app while under review, aims for an initial response within a week, and adds a security and QA pass for apps built with app components; MCP apps get tokens that only work against Asana's MCP server), Meta (medium; conditional - app creation is self-serve in the developer console, but any user without a role on the app triggers Meta's per-permission App Review, which requires a logged successful API call and a screen recording per permission plus sometimes business verification, with a decision documented within a week), Zoom (medium; conditional - app creation is self-serve in the Marketplace build flow and private, beta and account-internal apps need no review, while public and unlisted apps go through a two-phase operations-plus-security review with a documented response within 5 business days, and every scope added is itself a security-review request that can be rejected), LinkedIn (medium; conditional - app creation and the three open permissions (OIDC sign-in, share) are self-serve, but the app must be associated with a LinkedIn Page whose super admin has a documented 30-day window to verify it, and every permission beyond the open three comes from a separately approved product, with restricted marketing APIs evaluated case by case and no fixed timeline), Apple (medium; not-required - Sign in with Apple for the web is self-serve with no review, but it needs a paid Apple Developer Program membership ($99/year) and the client secret is never issued: you mint it yourself as an ES256-signed JWT with a hard six-month expiry, so rotation is a recurring task), Spotify (easy; conditional - app creation is self-serve with an immediate client ID/secret, but every new app starts in development mode capped at 5 allowlisted users with the owner needing Premium, and extended quota mode is documented as organization-only since May 15 2025 (250k MAU minimum) with a review taking up to six weeks), Dropbox (easy; conditional - app creation is self-serve with an immediate app key/secret, but development status caps the app at 500 linked users, the 50th linked user starts a documented two-week deadline to win production approval before linking freezes, and the production review enforces least-privilege permissions and permanently locks the app's name), GitLab (easy; not-required - user-owned, group-owned, and (on GitLab Self-Managed) instance-wide app creation are self-serve with the Application ID and secret issued at save; PKCE is recommended even for server apps, the secret is shown once and stored hashed, and access tokens expire after two hours with rotating refresh tokens), Xero (easy; conditional - app creation is self-serve with no review, but the free Starter tier caps at 5 connections, a 6th requires payment details (Core, $35 AUD/month), growth past 50 connections requires passing Xero's certification review (Plus, $245 AUD/month) with initial and annual security assessments at Advanced, and each Xero organisation can connect only 2 uncertified apps), Auth0 (easy; not-required - app creation is self-serve with an immediate client id/secret on every plan and no review at any tier; the gates are plan-based, with a free tier up to 25,000 monthly active users, dev/prod tenant configuration starting at Essentials, credit-card verification for custom domains, and rate limits that vary by plan and tenant type, PayPal (easy; conditional - sandbox development is fully self-serve with auto-created test accounts, but going live requires a verified Business account and app registration, with a documented 24-72-hour post-registration review for Merchant API apps (production calls allowed in the meantime, silence meaning a pass) and a Customer Service allowlist for Mass Pay and reference transactions, Square (easy; optional - connecting sellers via OAuth needs no Square review at all, with 5-minute single-use authorization codes, 30-day access tokens, and refresh tokens that never expire on the code flow (single-use, 90 days on PKCE); only the optional App Marketplace listing goes through Square's selective partner program, with no committed timeline, Twitch (easy; not-required - registration is self-serve with an immediate client ID and no review or tiers at all; the only prerequisite is 2FA on the account, client-secret rotation invalidates the old secret, user access tokens live about 4 hours against ~60-day app tokens, and refresh tokens are single-use and rotating, Box (easy; optional - a Platform App with the User app type is created in the Developer Console with a client ID and secret immediately, redirect URIs are exact-match and scopes are a console-side ceiling, the app type is fixed at creation so a User app can never become a Server app, nothing is reviewed to build or run, and the only approval is publishing to Box Integrations, which requires OAuth 2.0 and a completed submission reviewed by the Box Partner team with no published timeline), DigitalOcean (easy; not-required - no review anywhere: confidential apps register in the control panel with immediate credentials, and public clients (including MCP clients) can register themselves via Dynamic Client Registration; access tokens live 30 days for confidential clients versus one hour for public clients, refresh tokens are single-use and immediately invalidate the old access token, and omitting the scope parameter lets users pick granular permissions on the consent screen, Okta (medium; optional - building is self-serve on a free Integrator org (10-active-user cap, 90-day inactivity deactivation, unique business email required), while the optional OIN catalog listing is free but runs a tracked two-phase review whose confirmation email carries a per-submission expected date; OIDC integrations can't use a custom authorization server and SWA is no longer accepted)))))))

## What we learned validating against real sources

- Notion's long-documented console URL `notion.so/my-integrations` now 301-redirects to `notion.so/developers/connections`; guides and tutorials citing the old path are stale (observed 2026-10-20).
- Slack's review is only triggered by Marketplace submission, but Slack states commercial distribution *requires* Marketplace submission - so "skip the review" is not a real distribution strategy.
- GitHub and Google consoles are fully login-gated (observed via unauthenticated 302 redirects); no part of registration can be inspected without an account.
- Google's brand-verification result expires after 7 days if you don't publish - a trap for teams who verify early.
- Meta's developer docs moved from developers.facebook.com/docs/... to /documentation/... paths and Salesforce's docs moved from atlas.en-us paths to /docs/platform/... - both 301-redirect, and the library now cites the canonical targets where the claims were re-verified on the new pages (observed 2026-11-29). Several official sites (Meta, Salesforce, LinkedIn, Discord support, GitLab) answer datacenter HTTP clients with 400/403 while serving real browsers normally, so scripts/check_sources.py now reports those as REFUSED for a manual browser check instead of failing the run.

## Security notes

- User-supplied URLs are reduced to their origin (scheme://host) before any use - query, fragment and path are dropped because any of them can carry secrets, and URLs with embedded credentials are rejected. The form also warns against pasting anything sensitive. This reduces but cannot eliminate the risk of a user typing a secret as free text; inputs are sent to the configured third-party LLM API (see its data-use terms).
- All outbound fetching http/https only, host must resolve to public IPs only (no private/loopback/link-local/reserved), redirects followed manually (max 3) with every hop re-checked, and downloads capped at 2 MB.
- Generation queries are restricted to a conservative character set and length.
- No secrets in the repo; API keys come from environment variables only.

## Limitations

- Live generation quality depends on the search backend and the fetched pages; sites that block bots or render docs client-side yield thin evidence, which the guide will show as uncertainties.
- Hosted LLM availability is not guaranteed at any moment. On 2026-10-20 the Gemini API intermittently returned 429, 503, empty responses, and read timeouts; full live runs succeeded earlier that day (figma.com, resend.com), while a later unfamiliar-app run (Spotify) produced an honest partial guide and its bounded retry failed on upstream errors. The deployed demo was verified the same day: health, library and guide pages all live, and a fresh unfamiliar-app run (Spotify) passed end to end - official docs discovered, guide generated, every evidence entry citing a fetched page, unknowns labelled. Later the same day the deployed instance hit upstream 429 (rate limit) and 503 (demand spike) errors across gemini-3.6-flash and gemini-3.5-flash, so the deployment now runs the fallback chain (dashboard env: GEMINI_MODEL=gemini-3.6-flash, fallbacks gemini-3.5-flash) and shows a short 'Couldn't generate the guide right now. Please try again.' with a retry link when every model is unavailable. Free-tier rate limits are per Google Cloud project and per model (RPM/TPM/RPD; RPD resets midnight Pacific - ai.google.dev/gemini-api/docs/rate-limits), so a run can still fail upstream at any moment; retry later or switch `LLM_PROVIDER`. The pre-built library is unaffected.
- The agent cannot log into provider consoles, so "attempted setup" is limited to unauthenticated reachability checks; pre-requisites inside consoles (e.g. Slack's per-app queue estimate) are out of reach without accounts.
- Generated-guide caching uses local disk, which is ephemeral on free hosting.
- No user authentication; `/api/generate` is guarded only by a per-IP allowance (5 generations / 10 minutes) and a small global concurrency cap to protect the LLM budget. Fine for a take-home demo, not for public production use.

## AI-use disclosure

This project was built with AI assistance (design, code, and research), consistent with the assignment's guidance to use agents. All library-guide claims were validated against the linked official sources during the build, and the validation tooling is included so the reviewer can re-run it.

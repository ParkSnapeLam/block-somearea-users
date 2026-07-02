---
name: block-somearea-users
description: Block visitors from specific countries, regions, or geographic areas with verified fallback controls. Use when Codex is asked to block India or another area, evaluate CDN/WAF vs server vs application-layer blocking, configure Cloudflare WAF custom rules, Nginx/Apache GeoIP, or app-code geo restrictions, test that the target area is blocked while normal traffic still works, write a rollback plan, or produce a launch/security report.
---

# Block Some Area Users

## Core Workflow

Implement country or region blocking in this order. Move to the next layer automatically when the current layer is unavailable, cannot be changed with the available permissions, or fails verification after a reasonable retry.

1. CDN/WAF edge layer.
2. Web server layer.
3. Application code layer.

A layer is "effective" only when all of these are true:

- The rule or code is deployed/enabled.
- A non-target location can still reach the expected public pages or APIs.
- A target-country test returns the intended block/challenge response.
- The rule details, tests, limits, and rollback path are documented.

If any condition fails, record the reason, revert partial changes when appropriate, and try the next layer.

## Required Inputs

Discover missing values from the repo, DNS, Cloudflare, deployment dashboard, or browser state before asking the user.

- Target domain and hostnames, such as apex, `www`, API, upload, or asset subdomains.
- Target areas as ISO 3166-1 alpha-2 country codes, such as `IN`.
- Desired action: prefer `Block` unless the user asks for challenge-based gating.
- Hosting stack: Cloudflare Pages/Workers, self-hosted Nginx/Apache, Node/Express, Flask, static host, etc.
- Access path: API token, CLI auth, browser dashboard, server SSH, or local repo/deploy pipeline.

## Layer 1: CDN/WAF

Use the edge layer whenever the site is behind Cloudflare, AWS CloudFront/AWS WAF, another CDN, or a managed security gateway. For Cloudflare, read `references/cloudflare-waf.md`.

Cloudflare default expression:

```text
(http.host in {"example.com" "www.example.com"} and ip.src.country in {"IN"})
```

Use `eq` for one country and `in` for multiple countries. Include all hostnames that must be covered. For Cloudflare custom rules, prefer `ip.src.country` over older examples that use `ip.geoip.country`.

After deploying, verify the rule in the dashboard or ruleset API and run target/non-target tests. If the Cloudflare API is blocked by auth scope but the browser is logged in, use Chrome dashboard automation carefully. If neither works, proceed to Layer 2 or Layer 3.

## Layer 2: Web Server

Use this only when traffic reaches a controlled Nginx or Apache server and edge blocking is unavailable or failed. Read `references/server-layer.md`.

Requirements:

- Correct real client IP handling behind proxies/CDNs.
- A maintained GeoIP database such as MaxMind GeoLite2.
- A server config test before reload.
- A rollback copy of the previous config.

If the site is hosted on Cloudflare Pages, Vercel, Netlify, or another platform without self-managed Nginx/Apache, skip this layer and record it as not applicable.

## Layer 3: Application Code

Use this when edge/server controls are unavailable, or when the user needs custom product behavior for blocked regions. Read `references/app-layer.md`.

For Cloudflare Pages/Workers app code, prefer `request.cf.country`. For traditional Node/Express or Flask, use a GeoIP library and the true client IP from trusted proxy headers.

Deploy through the project's normal pipeline. Keep the change small and add a targeted test when feasible.

## Testing And Reporting

Always read `references/testing-reporting.md` before final verification or report writing.

Minimum tests:

- Non-target request to each covered hostname should not return the block response.
- Target-country request should return `403`, managed challenge, or the user-selected action.
- Dashboard/ruleset/event verification should show active rule and, when available, event hits.

Use a real VPN, trusted test location, or temporary public proxy only for simple public GET/HEAD requests. Do not transmit credentials, cookies, API keys, personal data, payment data, or private paths through public proxies.

Use `scripts/area_block_helper.py` to generate Cloudflare expressions and a repeatable Markdown test/report skeleton.

## Safety And Rollback

- Do not reveal tokens, cookies, or API keys in reports.
- Do not block broad crawler-heavy countries unless the user explicitly requests it and understands SEO impact.
- Prefer hostname-scoped expressions to account-wide or all-host rules.
- Document the exact rollback: disable/delete WAF rule, restore server config, or revert app commit.
- If a layer partially changes live infrastructure and then fails, disable or revert it before falling through unless keeping it is safer and explicitly documented.

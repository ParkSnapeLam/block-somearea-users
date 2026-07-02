# Cloudflare WAF Implementation

## Use When

Use Cloudflare WAF Custom Rules when the domain is proxied through Cloudflare and the user has dashboard, API, or Wrangler-authenticated access. This is the preferred layer for Cloudflare Pages, Workers, R2 custom domains, and ordinary proxied DNS records.

## Expression Patterns

Single country, scoped to specific hostnames:

```text
(http.host in {"example.com" "www.example.com"} and ip.src.country eq "IN")
```

Multiple countries:

```text
(http.host in {"example.com" "www.example.com"} and ip.src.country in {"IN" "PK"})
```

All hostnames in the zone:

```text
(ip.src.country eq "IN")
```

Prefer hostname-scoped rules unless the user explicitly wants every hostname in the zone blocked.

## Dashboard Path

1. Open the Cloudflare account and select the zone.
2. Go to Security -> Security rules.
3. Click Create rule -> Custom rules.
4. Enter a clear rule name, such as `Block India traffic for example.com`.
5. Use expression editor and paste the expression.
6. Choose action:
   - `Block` for hard denial.
   - `Managed Challenge` when avoiding false-positive hard blocks matters.
7. Deploy.

## API Notes

Use the Rulesets API only with a token that can edit zone rulesets. If API auth returns authentication or permission errors, try the dashboard. Do not keep token dumps in temp files; delete any temporary auth files after use.

## Verification Signals

Accept these as evidence:

- Rule list shows the rule, expression, action, and `Active` status.
- Rule event count increases after target-country test traffic.
- Target-country request returns Cloudflare `403` or a challenge response.
- Non-target request still returns the expected normal status.

## Common Failure Cases

- Wrong country field: use `ip.src.country`, not older `ip.geoip.country` examples.
- Missing subdomain: add API, `www`, upload, or asset hostnames to `http.host in {...}`.
- DNS-only record: WAF only applies to proxied Cloudflare traffic.
- API token lacks ruleset edit permission: use dashboard or a token with correct scope.

## Rollback

Disable or delete the custom rule. If the action was too strict, change `Block` to `Managed Challenge` instead of deleting.

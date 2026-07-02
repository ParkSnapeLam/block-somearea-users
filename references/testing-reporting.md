# Testing And Reporting

## Test Matrix

Always test the exact hostnames covered by the rule.

| Test | Expected |
|---|---|
| Non-target country -> apex domain | Normal status, usually 200/3xx |
| Non-target country -> www/API/upload hosts | Normal status for that host, not the block/challenge response |
| Target country -> every covered host | 403, challenge, or chosen blocking action |
| Dashboard/API verification | Active rule or deployed code shown |
| Event/log verification | At least one hit when the platform exposes events |

## Target-Country Testing

Preferred options:

1. A real VPN endpoint in the target country.
2. A trusted remote machine in the target country.
3. Cloud/security provider trace tooling.
4. A public proxy only for public GET/HEAD requests.

Never send cookies, credentials, API keys, payment data, private URLs, user uploads, or admin pages through public proxies.

Example public proxy test for a static public page:

```bash
curl -I -L --max-time 15 --proxy http://proxy.example:3128 https://example.com/
```

Verify proxy location separately:

```bash
curl --max-time 8 --proxy http://proxy.example:3128 https://ipinfo.io/country
```

## What To Record

Record:

- Date/time and timezone.
- Selected layer and skipped/fallback layers with reasons.
- Domain/hostnames covered.
- Target country codes.
- Rule name, ID, expression, and action.
- Test commands or summarized output.
- Non-target results.
- Target-country results.
- Dashboard/API event evidence.
- Known limitations, especially VPN/proxy bypass.
- Rollback steps.

Do not record:

- API tokens, cookies, auth headers, or private keys.
- Full personal account details unless needed for handoff.
- Sensitive request bodies.

## Report Shape

Use short sections:

1. Conclusion.
2. Solution comparison.
3. Implemented configuration.
4. Test results.
5. Limitations.
6. Rollback.
7. Local repo/deployment status.

For business users, translate the technical result into operational meaning: who is blocked, who is not, how confident the test is, and what remains bypassable.

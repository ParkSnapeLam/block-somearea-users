# Application Layer Implementation

## Use When

Use application-layer blocking when edge and server controls are unavailable, failed verification, or the product needs custom handling for restricted regions.

This layer requires a code change and a normal deployment. Keep the change small.

## Cloudflare Pages Or Workers

Cloudflare exposes country data on `request.cf.country`.

Minimal Worker-style pattern:

```ts
const BLOCKED_COUNTRIES = new Set(["IN"]);

function requestCountry(req: Request): string | undefined {
  return (req as Request & { cf?: { country?: string } }).cf?.country;
}

export default {
  async fetch(req: Request): Promise<Response> {
    const country = requestCountry(req)?.toUpperCase();

    if (country && BLOCKED_COUNTRIES.has(country)) {
      return new Response(
        "Access denied: this service is not available in your region.",
        {
          status: 403,
          headers: {
            "content-type": "text/plain; charset=utf-8",
            "cache-control": "no-store",
            "x-blocked-country": country,
          },
        },
      );
    }

    return appHandler.fetch(req);
  },
};
```

Place the check as early as possible in the request path, before expensive model calls, database work, or SSR.

## Node Or Express

Use this only with trusted proxy settings and a maintained GeoIP library/database.

```js
app.set("trust proxy", ["loopback", "linklocal", "uniquelocal"]);

app.use((req, res, next) => {
  const ip = req.ip;
  const geo = geoip.lookup(ip);

  if (geo?.country === "IN") {
    res.status(403).send("Access denied: this service is not available in your region.");
    return;
  }

  next();
});
```

Do not trust raw `X-Forwarded-For` unless the proxy chain is explicitly trusted.

## Flask

Use `geoip2` with a maintained database. Resolve the client IP only from trusted proxy headers.

```py
@app.before_request
def block_country():
    ip = request.remote_addr
    country = reader.country(ip).country.iso_code

    if country == "IN":
        abort(403, "Access denied: this service is not available in your region.")
```

## Tests

Add a focused unit or integration test when the framework makes it cheap:

- Simulate country `IN` and expect `403`.
- Simulate a non-target country and expect pass-through.
- Confirm missing/unknown country defaults to allow unless the user requested fail-closed.

## Rollback

Revert the code commit or disable the feature flag/env var if one was used. Document the deployment ID or commit hash in the report.

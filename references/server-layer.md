# Web Server Layer Implementation

## Use When

Use this layer only when the site is served by a self-managed Nginx or Apache server and the CDN/WAF layer cannot be used or did not pass verification.

Skip this layer for Cloudflare Pages, Vercel, Netlify, static object storage, or any managed host where the user does not control Nginx/Apache.

## Nginx With GeoIP2

Install `ngx_http_geoip2_module` and a maintained MaxMind GeoLite2 country database.

Example:

```nginx
http {
    geoip2 /etc/nginx/GeoLite2-Country.mmdb {
        $geoip2_country_code country iso_code;
    }

    map $geoip2_country_code $blocked_country {
        default 0;
        IN 1;
    }

    server {
        server_name example.com www.example.com;

        if ($blocked_country) {
            return 403;
        }

        location / {
            proxy_pass http://app_upstream;
        }
    }
}
```

Before reload:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

## Apache With MaxMindDB

Use `mod_maxminddb` and a maintained MaxMind database. Confirm module availability before editing production config.

Example:

```apache
<IfModule mod_maxminddb.c>
    MaxMindDBEnable On
    MaxMindDBFile DB /etc/apache2/GeoLite2-Country.mmdb
    MaxMindDBEnv MM_COUNTRY_CODE DB/country/iso_code

    SetEnvIf MM_COUNTRY_CODE "^IN$" BlockCountry

    <RequireAll>
        Require all granted
        Require not env BlockCountry
    </RequireAll>
</IfModule>
```

Before reload:

```bash
sudo apachectl configtest
sudo systemctl reload apache2
```

## Real Client IP

When behind a proxy or CDN, configure trusted proxy real-IP handling first. Do not trust arbitrary `X-Forwarded-For` headers from the open internet.

For Cloudflare-to-Nginx:

- Use `CF-Connecting-IP` only from Cloudflare IP ranges.
- Keep Cloudflare IP ranges updated.

## Verification

- Local config test passes.
- Server reload succeeds.
- Non-target public request returns normal response.
- Target-country request returns `403`.
- Logs show expected status without upstream app load when possible.

## Rollback

Restore the previous config file and reload the service. Keep a timestamped backup before editing production server config.

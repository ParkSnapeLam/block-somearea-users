#!/usr/bin/env python3
"""Generate geo-block expressions and lightweight verification reports."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CurlResult:
    url: str
    proxy: str | None
    status: str
    cf_ray: str
    error: str


def normalize_hosts(values: list[str]) -> list[str]:
    hosts: list[str] = []
    for value in values:
        for part in value.split(","):
            host = part.strip().lower()
            host = host.removeprefix("https://").removeprefix("http://").strip("/")
            if host and host not in hosts:
                hosts.append(host)
    return hosts


def normalize_countries(values: list[str]) -> list[str]:
    countries: list[str] = []
    for value in values:
        for part in value.split(","):
            code = part.strip().upper()
            if len(code) == 2 and code not in countries:
                countries.append(code)
    return countries


def cloudflare_expression(hosts: list[str], countries: list[str]) -> str:
    if not hosts:
        raise ValueError("At least one hostname is required.")
    if not countries:
        raise ValueError("At least one country code is required.")

    host_expr = " ".join(f'"{host}"' for host in hosts)
    if len(countries) == 1:
        country_expr = f'ip.src.country eq "{countries[0]}"'
    else:
        country_expr = "ip.src.country in {" + " ".join(f'"{c}"' for c in countries) + "}"
    return f"(http.host in {{{host_expr}}} and {country_expr})"


def run_curl_head(url: str, proxy: str | None = None, timeout: int = 15) -> CurlResult:
    cmd = ["curl", "-sS", "-I", "-L", "--max-time", str(timeout)]
    if proxy:
        cmd.extend(["--proxy", proxy])
    cmd.append(url)

    try:
        proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    except FileNotFoundError:
        return CurlResult(url, proxy, "ERR", "", "curl not found")

    output = proc.stdout + proc.stderr
    status = "ERR"
    cf_ray = ""
    for line in output.splitlines():
        lowered = line.lower()
        if line.startswith("HTTP/"):
            status = line.strip()
        elif lowered.startswith("cf-ray:"):
            cf_ray = line.strip()

    error = "" if proc.returncode == 0 else output.strip().splitlines()[-1] if output.strip() else str(proc.returncode)
    return CurlResult(url, proxy, status, cf_ray, error)


def proxy_country(proxy: str, timeout: int = 8) -> str:
    cmd = [
        "curl",
        "-sS",
        "--max-time",
        str(timeout),
        "--proxy",
        proxy,
        "https://ipinfo.io/country",
    ]
    proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        return "ERR"
    return proc.stdout.strip().upper()[:8] or "ERR"


def markdown_report(
    hosts: list[str],
    countries: list[str],
    expression: str,
    action: str,
    non_target_results: list[CurlResult],
    target_results: list[CurlResult],
    target_proxy_country: str | None,
) -> str:
    now = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    lines = [
        "# Area Block Verification Report",
        "",
        f"Generated: {now}",
        "",
        "## Configuration",
        "",
        f"- Hosts: {', '.join(hosts)}",
        f"- Countries: {', '.join(countries)}",
        f"- Preferred action: `{action}`",
        f"- Cloudflare expression: `{expression}`",
        "",
        "## Non-Target Tests",
        "",
        "| URL | Status | CF-Ray | Error |",
        "|---|---|---|---|",
    ]
    for result in non_target_results:
        lines.append(f"| `{result.url}` | `{result.status}` | `{result.cf_ray or '-'}` | `{result.error or '-'}` |")

    lines.extend(
        [
            "",
            "## Target-Country Tests",
            "",
        ]
    )
    if target_proxy_country:
        lines.append(f"Target proxy country check: `{target_proxy_country}`")
        lines.append("")
    lines.extend(["| URL | Proxy | Status | CF-Ray | Error |", "|---|---|---|---|---|"])
    for result in target_results:
        lines.append(
            f"| `{result.url}` | `{result.proxy or '-'}` | `{result.status}` | `{result.cf_ray or '-'}` | `{result.error or '-'}` |"
        )

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Public proxies are unreliable and must only be used for public GET/HEAD tests.",
            "- Country blocking can be bypassed by VPNs, proxies, Tor, or misclassified IP space.",
            "- Record dashboard/API evidence and rollback steps separately after live deployment.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hosts", nargs="+", required=True, help="Hostnames or comma-separated host list.")
    parser.add_argument("--countries", nargs="+", required=True, help="ISO country codes or comma-separated list.")
    parser.add_argument("--action", default="Block", help="Planned action, e.g. Block or Managed Challenge.")
    parser.add_argument("--target-proxy", help="Optional proxy for target-country public HEAD tests.")
    parser.add_argument("--skip-tests", action="store_true", help="Only print expression and metadata.")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of Markdown.")
    parser.add_argument("--out", help="Optional output file for the generated report.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    hosts = normalize_hosts(args.hosts)
    countries = normalize_countries(args.countries)
    expression = cloudflare_expression(hosts, countries)

    non_target_results: list[CurlResult] = []
    target_results: list[CurlResult] = []
    target_proxy_country: str | None = None

    if not args.skip_tests:
        for host in hosts:
            non_target_results.append(run_curl_head(f"https://{host}/"))
        if args.target_proxy:
            target_proxy_country = proxy_country(args.target_proxy)
            for host in hosts:
                target_results.append(run_curl_head(f"https://{host}/", proxy=args.target_proxy))

    if args.json:
        payload = {
            "hosts": hosts,
            "countries": countries,
            "action": args.action,
            "cloudflare_expression": expression,
            "target_proxy_country": target_proxy_country,
            "non_target_results": [result.__dict__ for result in non_target_results],
            "target_results": [result.__dict__ for result in target_results],
        }
        output = json.dumps(payload, indent=2, sort_keys=True)
    else:
        output = markdown_report(
            hosts,
            countries,
            expression,
            args.action,
            non_target_results,
            target_results,
            target_proxy_country,
        )

    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
    else:
        sys.stdout.write(output + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

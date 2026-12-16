"""Weekly numbers for the site, written to docs/search-data.md.

Run by .github/workflows/weekly-data.yml every Monday. Each source is optional:
if its secret is missing or the call fails, the file says so and the rest still runs.

Secrets (GitHub repo settings > Secrets and variables > Actions):
  GSC_CLIENT_ID, GSC_CLIENT_SECRET, GSC_REFRESH_TOKEN
                            OAuth client + read-only refresh token from the property owner (preferred)
  GSC_SERVICE_ACCOUNT_JSON  Google service account key with access to the Search Console property (fallback)
  BING_API_KEY              Bing Webmaster Tools API key
  GUMROAD_TOKEN             Gumroad access token
  CF_API_TOKEN              Cloudflare API token with Account Analytics: Read
"""
import datetime as dt
import json
import os
import pathlib

import requests

SITE = "https://requirementsfirst.com/"
HOST = "requirementsfirst.com"
CF_ACCOUNT = "5ff05ec8298729dc194f2a65d78f541a"
OUT = pathlib.Path(__file__).resolve().parents[2] / "docs" / "search-data.md"
TODAY = dt.date.today()
# Search Console data lags about 2 days; end windows 3 days back so they are complete.
END = TODAY - dt.timedelta(days=3)

out = [f"# Weekly search data\n\nGenerated {TODAY.isoformat()} by the Weekly data workflow. Windows end {END.isoformat()}.\n"]


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def previous_section(title):
    """Body of '## title' in the existing file, so a failed source keeps its last good numbers."""
    if not OUT.exists():
        return ""
    text = OUT.read_text()
    marker = f"\n## {title}\n"
    if marker not in text:
        return ""
    body = text.split(marker, 1)[1].split("\n## ", 1)[0]
    # Drop an older carry-over note so they don't stack up week after week.
    if body.lstrip("\n").startswith("_Carried over"):
        body = body.lstrip("\n").split("\n\n", 1)[1] if "\n\n" in body.lstrip("\n") else ""
    if body.strip().startswith(("Not available", "Not configured")):
        return ""
    return body


def section(title, fn):
    out.append(f"\n## {title}\n")
    try:
        out.append(fn())
    except Exception as e:  # keep going: one broken source must not hide the others
        err = f"{type(e).__name__}: {str(e)[:200]}"
        prev = previous_section(title)
        if prev.strip():
            out.append(f"\n_Carried over from the previous file because this week's pull failed ({err})._\n\n" + prev.lstrip("\n"))
        else:
            out.append(f"Not available: {err}\n")


def gsc():
    from google.auth.transport.requests import AuthorizedSession

    scopes = ["https://www.googleapis.com/auth/webmasters.readonly"]
    refresh = os.environ.get("GSC_REFRESH_TOKEN")
    key = os.environ.get("GSC_SERVICE_ACCOUNT_JSON")
    if refresh:
        # Read-only OAuth grant from the site owner's account. Used because Google
        # currently refuses to add new service accounts to Search Console.
        from google.oauth2.credentials import Credentials

        creds = Credentials(
            None,
            refresh_token=refresh,
            client_id=os.environ["GSC_CLIENT_ID"],
            client_secret=os.environ["GSC_CLIENT_SECRET"],
            token_uri="https://oauth2.googleapis.com/token",
            scopes=scopes,
        )
    elif key:
        from google.oauth2 import service_account

        creds = service_account.Credentials.from_service_account_info(json.loads(key), scopes=scopes)
    else:
        return "Not configured (no GSC_REFRESH_TOKEN or GSC_SERVICE_ACCOUNT_JSON secret).\n"
    s = AuthorizedSession(creds)
    url = f"https://searchconsole.googleapis.com/webmasters/v3/sites/{requests.utils.quote(SITE, safe='')}/searchAnalytics/query"

    def q(days, dims=None, limit=25):
        body = {"startDate": (END - dt.timedelta(days=days - 1)).isoformat(), "endDate": END.isoformat(), "rowLimit": limit}
        if dims:
            body["dimensions"] = dims
        r = s.post(url, json=body, timeout=60)
        r.raise_for_status()
        rows = r.json().get("rows", [])
        # The API breaks ties alphabetically; rank by clicks, then impressions.
        return sorted(rows, key=lambda x: (-x["clicks"], -x["impressions"]))

    def top(days, dims, n):
        return q(days, dims, 1000)[:n]

    def fmt(r):
        return r["clicks"], r["impressions"], f'{r["ctr"] * 100:.1f}%', f'{r["position"]:.1f}'

    md = ""
    tot = []
    for days in (7, 28):
        rows = q(days)
        tot.append([f"Last {days} days", *(fmt(rows[0]) if rows else (0, 0, "0%", "-"))])
    md += table(["Window", "Clicks", "Impressions", "CTR", "Position"], tot)
    md += "\n### Top pages, 28 days\n\n" + table(
        ["Page", "Clicks", "Impressions", "CTR", "Position"],
        [[r["keys"][0].replace(SITE, "/"), *fmt(r)] for r in top(28, ["page"], 25)],
    )
    md += "\n### Top queries, 28 days\n\n" + table(
        ["Query", "Clicks", "Impressions", "CTR", "Position"],
        [[r["keys"][0], *fmt(r)] for r in top(28, ["query"], 50)],
    )
    top20 = [r for r in q(28, ["query"], 1000) if r["position"] <= 20]
    md += "\n### Queries ranking in the top 20, 28 days\n\n" + table(
        ["Query", "Clicks", "Impressions", "CTR", "Position"], [[r["keys"][0], *fmt(r)] for r in top20[:40]]
    )
    # Which searches each page shows up for: the input for title and description rewrites.
    pages = {}
    for r in q(28, ["page", "query"], 5000):
        pages.setdefault(r["keys"][0].replace(SITE, "/"), []).append(r)
    md += "\n### Queries per page, 28 days (pages with 50+ impressions)\n"
    ranked = sorted(pages.items(), key=lambda kv: -sum(x["impressions"] for x in kv[1]))
    for page, rows in ranked:
        if sum(x["impressions"] for x in rows) < 50:
            continue
        rows = sorted(rows, key=lambda x: (-x["clicks"], -x["impressions"]))[:10]
        md += f"\n**{page}**\n\n" + table(["Query", "Clicks", "Impressions", "CTR", "Position"], [[x["keys"][1], *fmt(x)] for x in rows])
    return md


def bing():
    key = os.environ.get("BING_API_KEY")
    if not key:
        return "Not configured (BING_API_KEY secret missing).\n"
    r = requests.get(
        "https://ssl.bing.com/webmaster/api.svc/json/GetQueryStats",
        params={"siteUrl": SITE, "apikey": key},
        timeout=60,
    )
    r.raise_for_status()
    rows = r.json().get("d", [])
    agg = {}
    for x in rows:
        a = agg.setdefault(x["Query"], [0, 0])
        a[0] += x.get("Clicks", 0)
        a[1] += x.get("Impressions", 0)
    top = sorted(agg.items(), key=lambda kv: -kv[1][1])[:25]
    return table(["Query", "Clicks", "Impressions"], [[k, v[0], v[1]] for k, v in top]) if top else "No Bing query data yet.\n"


def gumroad():
    tok = os.environ.get("GUMROAD_TOKEN")
    if not tok:
        return "Not configured (GUMROAD_TOKEN secret missing).\n"
    r = requests.get("https://api.gumroad.com/v2/products", params={"access_token": tok}, timeout=60)
    r.raise_for_status()
    prods = r.json().get("products", [])
    rows = [
        [p.get("name"), p.get("formatted_price"), p.get("sales_count", 0), f'${(p.get("sales_usd_cents") or 0) / 100:.2f}', p.get("short_url")]
        for p in prods
    ]
    return table(["Product", "Price", "Sales (incl. $0)", "Revenue", "Link"], rows)


def cloudflare():
    tok = os.environ.get("CF_API_TOKEN")
    if not tok:
        return "Not configured (CF_API_TOKEN secret missing).\n"
    start = (TODAY - dt.timedelta(days=7)).isoformat()
    query = """
    query($acct: String!, $start: Date!, $end: Date!, $host: String!) {
      viewer { accounts(filter: {accountTag: $acct}) {
        paths: rumPageloadEventsAdaptiveGroups(limit: 40, orderBy: [count_DESC],
          filter: {date_geq: $start, date_leq: $end, requestHost: $host}) {
          count sum { visits } dimensions { requestPath } }
        refs: rumPageloadEventsAdaptiveGroups(limit: 15, orderBy: [count_DESC],
          filter: {date_geq: $start, date_leq: $end, requestHost: $host}) {
          count dimensions { refererHost } }
      } }
    }"""
    r = requests.post(
        "https://api.cloudflare.com/client/v4/graphql",
        headers={"Authorization": f"Bearer {tok}"},
        json={"query": query, "variables": {"acct": CF_ACCOUNT, "start": start, "end": TODAY.isoformat(), "host": HOST}},
        timeout=60,
    )
    r.raise_for_status()
    data = r.json()
    if data.get("errors"):
        raise RuntimeError(json.dumps(data["errors"])[:300])
    acct = data["data"]["viewer"]["accounts"][0]
    paths = acct["paths"]
    downloads = [p for p in paths if p["dimensions"]["requestPath"].startswith("/download/")]
    md = "Sampled counts, last 7 days. Downloads are page views of /download/<file>/.\n\n"
    md += "### Downloads\n\n" + (
        table(["File", "Downloads"], [[p["dimensions"]["requestPath"], p["count"]] for p in downloads]) if downloads else "None.\n"
    )
    md += "\n### Top paths\n\n" + table(["Path", "Page views", "Visits"], [[p["dimensions"]["requestPath"], p["count"], p["sum"]["visits"]] for p in paths[:25]])
    md += "\n### Referrers\n\n" + table(["Referrer", "Page views"], [[p["dimensions"]["refererHost"] or "(direct)", p["count"]] for p in acct["refs"]])
    return md


if not any(os.environ.get(k) for k in ("GSC_REFRESH_TOKEN", "GSC_SERVICE_ACCOUNT_JSON", "BING_API_KEY", "GUMROAD_TOKEN", "CF_API_TOKEN")):
    # No secrets yet: keep whatever numbers are already in the file (e.g. pulled by hand or by the laptop task).
    print("No API secrets configured; leaving docs/search-data.md unchanged.")
    raise SystemExit(0)

section("Google Search Console", gsc)
section("Bing Webmaster Tools", bing)
section("Gumroad", gumroad)
section("Cloudflare Web Analytics", cloudflare)

OUT.parent.mkdir(exist_ok=True)
OUT.write_text("".join(out))
print(OUT.read_text())

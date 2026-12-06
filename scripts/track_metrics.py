"""Append one dated row of project metrics to a CSV file.

Collects, where available:
  GitHub:   stars, forks, watchers, open issues, total issues, total pull requests,
            and (with a token that has push access) 14-day views and clones
  PyPI:     downloads in the last day, week, and month, and all-time downloads
            without mirrors (from pypistats.org)
  Zenodo:   views and downloads of the software record
  DataCite: citation count recorded for the DOI

A source that fails leaves its columns empty rather than stopping the run.

Usage:
  python scripts/track_metrics.py --out metrics/metrics.csv
Environment:
  GITHUB_TOKEN  optional; raises the GitHub rate limit
  METRICS_TOKEN optional; a token with push access, needed for traffic data
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
from pathlib import Path

import requests

OWNER, REPO = "satish888", "tug-sense"
PYPI_NAME = "tug-sense"
ZENODO_RECORD = "24860967"
DOI = "10.5281/zenodo.24860967"
TIMEOUT = 30

FIELDS = [
    "date",
    "gh_stars", "gh_forks", "gh_watchers", "gh_open_issues",
    "gh_issues_total", "gh_prs_total", "gh_views_14d", "gh_clones_14d",
    "pypi_last_day", "pypi_last_week", "pypi_last_month", "pypi_total_without_mirrors",
    "zenodo_views", "zenodo_downloads",
    "datacite_citations",
]


def _get(url: str, token: str | None = None, **params) -> dict | None:
    headers = {"Accept": "application/vnd.github+json"} if "api.github.com" in url else {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        r = requests.get(url, headers=headers, params=params or None, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def github(token: str | None, traffic_token: str | None) -> dict:
    out: dict = {}
    repo = _get(f"https://api.github.com/repos/{OWNER}/{REPO}", token)
    if repo:
        out.update(
            gh_stars=repo.get("stargazers_count"),
            gh_forks=repo.get("forks_count"),
            gh_watchers=repo.get("subscribers_count"),
            gh_open_issues=repo.get("open_issues_count"),
        )
    for kind, key in (("issue", "gh_issues_total"), ("pr", "gh_prs_total")):
        res = _get("https://api.github.com/search/issues", token, q=f"repo:{OWNER}/{REPO} type:{kind}")
        if res:
            out[key] = res.get("total_count")
    if traffic_token:
        views = _get(f"https://api.github.com/repos/{OWNER}/{REPO}/traffic/views", traffic_token)
        clones = _get(f"https://api.github.com/repos/{OWNER}/{REPO}/traffic/clones", traffic_token)
        if views:
            out["gh_views_14d"] = views.get("count")
        if clones:
            out["gh_clones_14d"] = clones.get("count")
    return out


def pypi() -> dict:
    out: dict = {}
    recent = _get(f"https://pypistats.org/api/packages/{PYPI_NAME}/recent")
    if recent and "data" in recent:
        d = recent["data"]
        out.update(pypi_last_day=d.get("last_day"), pypi_last_week=d.get("last_week"),
                   pypi_last_month=d.get("last_month"))
    overall = _get(f"https://pypistats.org/api/packages/{PYPI_NAME}/overall", mirrors="false")
    if overall and "data" in overall:
        out["pypi_total_without_mirrors"] = sum(row.get("downloads", 0) for row in overall["data"])
    return out


def zenodo() -> dict:
    rec = _get(f"https://zenodo.org/api/records/{ZENODO_RECORD}")
    stats = (rec or {}).get("stats") or {}
    return {"zenodo_views": stats.get("views"), "zenodo_downloads": stats.get("downloads")}


def datacite() -> dict:
    res = _get(f"https://api.datacite.org/dois/{DOI}")
    attrs = ((res or {}).get("data") or {}).get("attributes") or {}
    return {"datacite_citations": attrs.get("citationCount")}


def collect() -> dict:
    row = {"date": dt.date.today().isoformat()}
    row.update(github(os.environ.get("GITHUB_TOKEN"), os.environ.get("METRICS_TOKEN")))
    row.update(pypi())
    row.update(zenodo())
    row.update(datacite())
    return row


def append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in FIELDS})


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default="metrics/metrics.csv", help="CSV file to append to")
    args = p.parse_args()
    row = collect()
    append(Path(args.out), row)
    for k in FIELDS:
        print(f"{k:28s}{'' if row.get(k) is None else row.get(k)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

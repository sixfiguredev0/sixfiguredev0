"""Refresh stats.json: age, commit count, year. Run weekly by .github/workflows/stats.yml.

Env:
  GH_TOKEN    token that can read all of the user's repos, private included (else commits stay as they are)
  BIRTH_DATE  YYYY-MM-DD (else age stays as it is); kept in a secret, never written to the repo
"""
import json
import os
import urllib.request
from datetime import date
from pathlib import Path

USER = "sixfiguredev0"
STATS = Path(__file__).parent / "stats.json"


def api(path: str, token: str):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req) as r:
        body = r.read()
    return json.loads(body) if body else []  # empty repos answer 204


def count_commits(token: str) -> int:
    """Commits by USER on the default branch of every repo they own, forks excluded."""
    total, page = 0, 1
    while True:
        repos = api(f"/user/repos?affiliation=owner&per_page=100&page={page}", token)
        if not repos:
            return total
        for repo in repos:
            if repo["fork"]:
                continue
            people = api(f"/repos/{repo['full_name']}/contributors?per_page=100", token)
            total += sum(p["contributions"] for p in people if p.get("login") == USER)
        page += 1


def age_on(today: date, born: date) -> int:
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def main() -> None:
    stats = json.loads(STATS.read_text(encoding="utf-8"))
    today = date.today()
    stats["YEAR"] = str(today.year)
    if os.environ.get("BIRTH_DATE"):
        stats["AGE"] = str(age_on(today, date.fromisoformat(os.environ["BIRTH_DATE"])))
    if os.environ.get("GH_TOKEN"):
        n = count_commits(os.environ["GH_TOKEN"])
        stats["COMMITS"] = f"{n // 10 * 10}+"  # floor, so the claim is never above the truth
    STATS.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in stats.items()})


if __name__ == "__main__":
    assert age_on(date(2026, 12, 4), date(2007, 12, 5)) == 18
    assert age_on(date(2026, 12, 5), date(2007, 12, 5)) == 19
    main()

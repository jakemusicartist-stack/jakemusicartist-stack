#!/usr/bin/env python3
"""Fetch public GitHub profile, repository, and contribution stats into data/stats.json."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "profile.json"
OUT_PATH = ROOT / "data" / "stats.json"


def http_get(url: str, accept: str | None = None) -> str:
    headers = {"User-Agent": "profile-card-builder"}
    if accept:
        headers["Accept"] = accept
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_contributions(html: str) -> tuple[int, list[dict]]:
    total = 0
    m = re.search(r"([\d,]+)\s+contributions?\s+in", html, re.IGNORECASE)
    if m:
        total = int(m.group(1).replace(",", ""))

    # Map tooltip IDs (contribution-day-component-*) to exact counts when available
    counts_by_id: dict[str, int] = {}
    for tm in re.finditer(
        r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>',
        html,
    ):
        cid, label = tm.group(1), tm.group(2).strip()
        if "no contributions" in label.lower():
            counts_by_id[cid] = 0
        else:
            cm = re.search(r"(\d+)\s+contribution", label, re.IGNORECASE)
            if cm:
                counts_by_id[cid] = int(cm.group(1))

    days: list[dict] = []
    # Parse each contribution cell robustly
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        lm = re.search(r'data-level="(\d)"', tag)
        im = re.search(r'id="([^"]+)"', tag)
        if not dm or not lm:
            continue
        date_str = dm.group(1)
        level = int(lm.group(1))
        cid = im.group(1) if im else ""
        count = counts_by_id.get(cid, level)
        days.append({"date": date_str, "level": level, "count": count})

    days.sort(key=lambda d: d["date"])
    if total == 0 and days:
        total = sum(d["count"] for d in days)
    return total, days


def compute_streaks(days: list[dict]) -> tuple[int, int, int]:
    active_days = sum(1 for d in days if d["level"] > 0 or d["count"] > 0)
    longest = 0
    current_run = 0
    for d in days:
        if d["level"] > 0 or d["count"] > 0:
            current_run += 1
            if current_run > longest:
                longest = current_run
        else:
            current_run = 0

    # Current streak walks backwards from the last active day within today/yesterday
    cur_streak = 0
    if days:
        idx = len(days) - 1
        if idx >= 0 and days[idx]["level"] == 0 and days[idx]["count"] == 0:
            idx -= 1
        while idx >= 0 and (days[idx]["level"] > 0 or days[idx]["count"] > 0):
            cur_streak += 1
            idx -= 1

    return active_days, longest, cur_streak


def main() -> None:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    username = profile["username"]

    user = json.loads(
        http_get(f"https://api.github.com/users/{username}", "application/vnd.github+json")
    )
    repos = json.loads(
        http_get(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=100",
            "application/vnd.github+json",
        )
    )
    contrib_html = http_get(f"https://github.com/users/{username}/contributions")
    total_contribs, days = parse_contributions(contrib_html)
    active_days, longest_streak, current_streak = compute_streaks(days)

    lang_counts: dict[str, int] = {}
    stars_by_repo: dict[str, int] = {}
    total_stars = 0
    original_count = 0
    fork_count = 0
    for r in repos:
        if r.get("name", "").lower() == username.lower():
            continue
        if r.get("fork"):
            fork_count += 1
        else:
            original_count += 1
        st = int(r.get("stargazers_count", 0))
        stars_by_repo[r["name"]] = st
        total_stars += st
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    languages = [
        {"name": k, "count": v}
        for k, v in sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]

    date_start = days[0]["date"] if days else ""
    date_end = days[-1]["date"] if days else dt.date.today().isoformat()

    stats = {
        "username": username,
        "updated_at": dt.date.today().isoformat(),
        "date_range": {"start": date_start, "end": date_end},
        "public_repos": int(user.get("public_repos", len(repos))),
        "original_repos": original_count,
        "fork_repos": fork_count,
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "total_stars": total_stars,
        "stars_by_repo": stars_by_repo,
        "total_contributions": total_contribs,
        "active_days": active_days,
        "longest_streak": longest_streak,
        "current_streak": current_streak,
        "languages": languages,
        "contributions": days,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(
        f"Saved {OUT_PATH}: {total_contribs} contributions, "
        f"{active_days} active days, {stats['public_repos']} repos, {total_stars} stars."
    )


if __name__ == "__main__":
    main()

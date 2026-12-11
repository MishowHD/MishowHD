#!/usr/bin/env python3
"""Render the terminal cards from live GitHub data.

Reads assets/terminal.tmpl.svg and writes assets/terminal-dark.svg and
assets/terminal-light.svg with real numbers from the public GitHub API.
Standard library only, so it runs anywhere Python 3 is installed.
"""

import json
import os
import urllib.request

USER = os.environ.get("GH_USER", "MishowHD")
TOKEN = os.environ.get("GITHUB_TOKEN")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "assets", "terminal.tmpl.svg")

THEMES = {
    "dark": {
        "FG": "#e6edf3",
        "ACCENT": "#eec35e",
        "MUTED": "#8b949e",
        "BORDER": "#30363d",
        "TITLE_BG": "#161b22",
    },
    "light": {
        "FG": "#1f2328",
        "ACCENT": "#9a6700",
        "MUTED": "#59636e",
        "BORDER": "#d0d7de",
        "TITLE_BG": "#f6f8fa",
    },
}


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def commits():
    try:
        return api(f"/search/commits?q=author:{USER}&per_page=1").get("total_count")
    except Exception:
        return None


def main():
    user = api(f"/users/{USER}")
    since = (user.get("created_at") or "")[:4]
    total_commits = commits()

    parts = [f"repos {user.get('public_repos', 0)}"]
    if total_commits is not None:
        parts.append(f"commits {total_commits}")
    parts.append(f"followers {user.get('followers', 0)}")
    parts.append(f"since {since}")
    stats = " · ".join(parts)

    with open(TEMPLATE, encoding="utf-8") as handle:
        template = handle.read()

    for name, palette in THEMES.items():
        svg = template
        for key, value in palette.items():
            svg = svg.replace("{{" + key + "}}", value)
        svg = svg.replace("{{STATS}}", stats)
        out = os.path.join(ROOT, "assets", f"terminal-{name}.svg")
        with open(out, "w", encoding="utf-8") as handle:
            handle.write(svg)
        print(f"wrote {out}: {stats}")


if __name__ == "__main__":
    main()

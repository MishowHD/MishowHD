#!/usr/bin/env python3
"""Render the terminal cards from live GitHub data.

Reads assets/terminal.tmpl.svg and writes assets/terminal-dark.svg and
assets/terminal-light.svg with real numbers from the public GitHub API.
Standard library only, so it runs anywhere Python 3 is installed.
"""

import json
import os
import urllib.parse
import urllib.request

USER = os.environ.get("GH_USER", "MishowHD")
TOKEN = os.environ.get("GITHUB_TOKEN")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "assets", "terminal.tmpl.svg")

THEMES = {
    # GitHub dark palette, with a gruvbox yellow accent.
    "dark": {
        "FG": "#e6edf3",
        "ACCENT": "#fabd2f",
        "MUTED": "#8b949e",
        "BORDER": "#30363d",
        "TITLE_BG": "#161b22",
    },
    # GitHub light palette, with the gruvbox light accent.
    "light": {
        "FG": "#1f2328",
        "ACCENT": "#b57614",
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


def search_total(kind, query):
    try:
        quoted = urllib.parse.quote(query)
        return api(f"/search/{kind}?q={quoted}&per_page=1").get("total_count")
    except Exception:
        return None


def main():
    user = api(f"/users/{USER}")
    q = lambda extra: f"author:{USER} {extra}".strip()

    values = {
        "REPOS": user.get("public_repos", 0),
        "COMMITS": search_total("commits", q("")),
        "PRS": search_total("issues", q("type:pr")),
        "MERGED": search_total("issues", q("type:pr is:merged")),
        "ISSUES": search_total("issues", q("type:issue")),
        "REVIEWS": search_total("issues", f"reviewed-by:{USER} type:pr"),
        "FOLLOWERS": user.get("followers", 0),
        "SINCE": (user.get("created_at") or "")[:4],
    }

    with open(TEMPLATE, encoding="utf-8") as handle:
        template = handle.read()

    for name, palette in THEMES.items():
        svg = template
        for key, value in palette.items():
            svg = svg.replace("{{" + key + "}}", value)
        for key, value in values.items():
            svg = svg.replace("{{" + key + "}}", "—" if value is None else str(value))
        out = os.path.join(ROOT, "assets", f"terminal-{name}.svg")
        with open(out, "w", encoding="utf-8") as handle:
            handle.write(svg)
        print(f"wrote {out}: " + " ".join(f"{k}={values[k]}" for k in values))


if __name__ == "__main__":
    main()

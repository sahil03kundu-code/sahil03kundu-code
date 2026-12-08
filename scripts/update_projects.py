"""Refreshes the "Every public project" table in README.md once a day.

Lists every public repository Sahil owns (forks marked), newest first, between
the PROJECTS:START / PROJECTS:END markers. Nothing is ever hidden or removed.
Local preview: python scripts/update_projects.py --from-json repos.json
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

USER = os.environ.get("GH_USER", "sahil03kundu-code")
README = Path(__file__).resolve().parent.parent / "README.md"
DOTS = {"Python": "🟦", "Jupyter Notebook": "🟧", "HTML": "🟥", "JavaScript": "🟨", "TypeScript": "🟦"}


def fetch():
    import requests

    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
    repos, page = [], 1
    while True:
        r = requests.get(
            f"https://api.github.com/users/{USER}/repos",
            params={"type": "owner", "per_page": 100, "page": page, "sort": "pushed"},
            headers=headers,
            timeout=30,
        )
        r.raise_for_status()
        batch = r.json()
        repos += batch
        if len(batch) < 100:
            return repos
        page += 1


def when(iso):
    d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    days = (datetime.now(timezone.utc) - d).days
    if days < 1:
        return "today"
    if days < 31:
        return f"{days}d ago"
    return d.strftime("%b %Y")


def render(repos):
    repos = [r for r in repos if not r.get("private") and r["name"].lower() != USER.lower()]
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    rows = ["| Project | What it is | Stack | Updated |", "|:--|:--|:--|:--|"]
    for r in repos:
        name = f"[**{r['name']}**]({r['html_url']})" + (" `fork`" if r.get("fork") else "")
        desc = (r.get("description") or "").replace("|", "/").strip() or "—"
        lang = r.get("language") or "—"
        dot = DOTS.get(lang, "⬜") if lang != "—" else ""
        rows.append(f"| {name} | {desc} | {dot} {lang} | {when(r['pushed_at'])} |")
    return "\n".join(rows)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--from-json":
        repos = json.loads(Path(sys.argv[2]).read_text())
    else:
        repos = fetch()
    text = README.read_text(encoding="utf-8")
    block = f"<!-- PROJECTS:START -->\n{render(repos)}\n<!-- PROJECTS:END -->"
    new = re.sub(r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->", lambda _: block, text, flags=re.S)
    README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()

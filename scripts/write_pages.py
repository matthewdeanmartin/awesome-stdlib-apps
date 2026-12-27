"""Write a page in content/community for each app in community.toml that opened without packages."""

import json
import re
import shutil
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "content" / "community"
SCHEMA = {
    "Developer tools": "DeveloperApplication", "Games": "GameApplication", "Game tools": "GameApplication",
    "Learning": "EducationalApplication", "Money and business": "BusinessApplication",
    "Notes, tasks and time": "BusinessApplication", "Music, video and pictures": "MultimediaApplication",
}


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower().replace("'", "")).strip("-")


def page(app, name):
    notes = []
    if "needs" in app:
        notes.append(f"- **It also needs:** {app['needs']}.")
    if "system" in app:
        notes.append(f"- **Made for:** {app['system']}. The window opens on other systems, but some features won't work there.")
    if "language" in app:
        notes.append(f"- **Language:** the window is in {app['language'].replace(', ', ' or ')}.")
    fields = {
        "Title": app["title"], "App": name, "Slug": slugify(app["title"]), "Category": app["category"],
        "Schema": SCHEMA.get(app["category"], "UtilitiesApplication"), "Owner": app["repo"].split("/")[0],
        "Docs": f"https://github.com/{app['repo']}#readme", "Description": app["description"] + ".",
        "Pick": app.get("pick", ""),
    }
    head = "".join(f"{key}: {value}\n" for key, value in fields.items() if value != "")
    return head + "\n" + ("## Before you start\n\n" + "\n".join(notes) + "\n" if notes else "")


def main():
    apps = tomllib.loads((ROOT / "community.toml").read_text(encoding="utf-8"))["app"]
    facts = {item["name"]: item for item in json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))}
    shutil.rmtree(PAGES, ignore_errors=True)
    PAGES.mkdir(parents=True)
    for app in apps:
        name = app["repo"].replace("/", "__")
        if facts.get(name, {}).get("status") == "opens":
            path = PAGES / f"{slugify(app['title'])}.md"
            if path.exists():
                raise SystemExit(f"two apps have the title {app['title']}")
            path.write_text(page(app, name), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

"""Check the built site: internal links, titles, descriptions, and that listed apps really open."""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.h1, self.title, self.description = [], set(), 0, "", ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.links += [attrs[key] for key in ("href", "src") if attrs.get(key)]
        if "id" in attrs:
            self.ids.add(attrs["id"])
        self.h1 += tag == "h1"
        self.in_title = tag == "title"
        if attrs.get("name") == "description":
            self.description = attrs.get("content", "")

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            self.in_title = False


def main():
    problems, pages, titles = [], {}, {}
    for path in OUTPUT.rglob("*.html"):
        page = pages[path.resolve()] = Page()
        page.feed(path.read_text(encoding="utf-8"))
    for path, page in pages.items():
        name = path.relative_to(OUTPUT.resolve()).as_posix()
        if page.h1 != 1:
            problems.append(f"{name}: {page.h1} h1 headings")
        if not page.description or len(page.description) > 200:
            problems.append(f"{name}: description is {len(page.description)} characters")
        if page.title in titles:
            problems.append(f"{name}: same title as {titles[page.title]}")
        titles[page.title] = name
        for link in page.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                continue
            target = path if not parts.path else (OUTPUT / parts.path.lstrip("/")).resolve()
            target = target / "index.html" if target.is_dir() else target
            if not target.exists():
                problems.append(f"{name}: broken link {link}")
            elif parts.fragment and target in pages and parts.fragment not in pages[target].ids:
                problems.append(f"{name}: no #{parts.fragment} in {parts.path or name}")

    facts = {item["name"]: item for item in json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))}
    listed = set()
    for path in [*(ROOT / "content" / "apps").glob("*.md"), *(ROOT / "content" / "community").glob("*.md")]:
        app = re.search(r"^App: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE).group(1).strip()
        listed.add(app)
        if facts.get(app, {}).get("status") != "opens":
            problems.append(f"{path.name}: {app} does not open without packages")
        else:
            slug = re.search(r"^Slug: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE).group(1).strip()
            built = (OUTPUT / "apps" / slug / "index.html").read_text(encoding="utf-8")
            if not re.search(rf"(^|<code>){re.escape(facts[app]['command'])}</code>", built, re.MULTILINE):
                problems.append(f"{path.name}: the page doesn't show its command on a line of its own")
    problems += [f"{name} opens but has no page" for name, item in facts.items() if item["status"] == "opens" and name not in listed]

    sitemap = re.findall(r"<loc>(.*?)</loc>", (OUTPUT / "sitemap.xml").read_text(encoding="utf-8"))
    built = {"/" + path.parent.relative_to(OUTPUT).as_posix().removeprefix(".") for path in OUTPUT.rglob("index.html")}
    if missing := built ^ {link.rstrip("/") or "/" for link in sitemap}:
        problems.append(f"sitemap.xml and the pages differ: {sorted(missing)}")

    print("\n".join(problems) or f"{len(pages)} pages, {len(listed)} apps, no problems")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())

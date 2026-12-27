"""Site settings. App facts come from data/results.json, written by "make check-apps"."""

import json
import struct
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SITENAME = "Awesome Stdlib Apps"
SITEDESCRIPTION = (
    "A directory of Python desktop apps that run from a git clone with only the standard library and tkinter. "
    "No pip, no installer and no administrator rights."
)
SITEURL = ""
REPO = "https://github.com/matthewdeanmartin/awesome-stdlib-apps"
AUTHOR = "Matthew Martin"
TIMEZONE = "UTC"
DEFAULT_LANG = "en"
MENU = [("All apps", ""), ("How to run an app", "run/"), ("How apps are checked", "checks/")]

PATH = "content"
ARTICLE_PATHS = ["apps"]
PAGE_PATHS = ["pages"]
THEME = "theme"
OUTPUT_PATH = "output"
DELETE_OUTPUT_DIRECTORY = True

ARTICLE_URL, ARTICLE_SAVE_AS = "apps/{slug}/", "apps/{slug}/index.html"
PAGE_URL, PAGE_SAVE_AS = "{slug}/", "{slug}/index.html"
CATEGORY_URL, CATEGORY_SAVE_AS = "kind/{slug}/", "kind/{slug}/index.html"
AUTHOR_SAVE_AS = TAG_SAVE_AS = ""
USE_FOLDER_AS_CATEGORY = False
DIRECT_TEMPLATES = ["index", "404", "sitemap"]
SITEMAP_SAVE_AS = "sitemap.xml"
DEFAULT_PAGINATION = False
DEFAULT_DATE = "fs"
FEED_ALL_ATOM = CATEGORY_FEED_ATOM = TRANSLATION_FEED_ATOM = AUTHOR_FEED_ATOM = AUTHOR_FEED_RSS = None

FACTS = {item["name"]: item for item in json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))}


def png_size(path):
    return struct.unpack(">II", path.read_bytes()[16:24])


SCREENSHOTS = {path.stem: png_size(path) for path in (ROOT / "data" / "screenshots").glob("*.png")}


def python_version(spec):
    if not spec:
        return "3"
    return spec.removeprefix(">=") + " or newer" if spec.startswith(">=") else spec


def long_date(text):
    day = date.fromisoformat(text)
    return f"{day:%B} {day.day}, {day.year}"


def run_lines(fact, setup=None):
    """The commands to copy, one per line."""
    lines = []
    if not fact["in_python"]:
        folder = fact["clone_url"].rsplit("/", 1)[-1].removesuffix(".git")
        lines = [f"git clone {fact['clone_url']}", f"cd {folder}/{fact['folder']}".rstrip("/")]
    return "\n".join([*lines, *([setup] if setup else []), fact["command"]])


JINJA_FILTERS = {"python_version": python_version, "long_date": long_date, "run_lines": run_lines}

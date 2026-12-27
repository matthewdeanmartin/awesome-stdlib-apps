"""Site settings. App facts come from data/results.json, written by "make check-apps"."""

import json
import re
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
MENU = [("Home", ""), ("All apps", "apps/"), ("How to run an app", "run/"), ("How apps are checked", "checks/")]

PATH = "content"
ARTICLE_PATHS = ["apps", "community"]
PAGE_PATHS = ["pages"]
THEME = "theme"
OUTPUT_PATH = "output"
DELETE_OUTPUT_DIRECTORY = True

ARTICLE_URL, ARTICLE_SAVE_AS = "apps/{slug}/", "apps/{slug}/index.html"
PAGE_URL, PAGE_SAVE_AS = "{slug}/", "{slug}/index.html"
CATEGORY_URL, CATEGORY_SAVE_AS = "kind/{slug}/", "kind/{slug}/index.html"
AUTHOR_SAVE_AS = TAG_SAVE_AS = ""
USE_FOLDER_AS_CATEGORY = False
DIRECT_TEMPLATES = ["index", "all", "404", "sitemap"]
ALL_SAVE_AS = "apps/index.html"
SITEMAP_SAVE_AS = "sitemap.xml"
DEFAULT_PAGINATION = False
DEFAULT_DATE = "fs"
FEED_ALL_ATOM = CATEGORY_FEED_ATOM = TRANSLATION_FEED_ATOM = AUTHOR_FEED_ATOM = AUTHOR_FEED_RSS = None

FACTS = {item["name"]: item for item in json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))}


def png_size(path):
    return struct.unpack(">II", path.read_bytes()[16:24])


SCREENSHOTS = {path.stem: png_size(path) for path in (ROOT / "data" / "screenshots").glob("*.png")}


def python_version(spec):
    simple = re.fullmatch(r">=\s*(\d+\.\d+)(\.0)?(\s*,\s*<\s*4(\.0)?)?", spec)
    return f"{simple[1]} or newer" if simple else spec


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


def first(apps):
    """Picks first, then by title."""
    return sorted(apps, key=lambda app: (int(getattr(app, "pick", 1000)), app.title.lower()))


def picks(apps):
    return [app for app in first(apps) if hasattr(app, "pick")]


CATEGORY_TEXT = {
    "AI tools": "Chat windows, usage meters and helpers for AI models and coding agents. Most need an AI service or a local model.",
    "Comes with Python": "Desktop apps that are part of Python itself. If you have Python, you already have them.",
    "Data and statistics": "Open SQLite databases, run queries, and do statistics on your own data.",
    "Developer tools": "Design windows, explore code, manage packages and try small programming languages.",
    "Files and folders": "Browse, compare, sort and sync files, find duplicates, and see what fills your disk.",
    "Game tools": "Saved-game editors, calculators and converters for players and modders.",
    "Games": "Chess, arcade classics, puzzles, card games and desktop toys.",
    "Learning": "Learn Python, arithmetic, machine learning and how computers work.",
    "Money and business": "Budgets, bank statements, stock, bookings and tills.",
    "Music, video and pictures": "Subtitles, sheet music, downloads and drawing on the screen.",
    "Network and web": "Transfer files, watch network paths, calculate subnets and save web pages.",
    "Notes, tasks and time": "Timers, timesheets, task boards, journals, clipboards and calculators.",
    "Science and engineering": "Graphing, spectra, sequence alignment, electronics and design calculators.",
    "System and security": "PATH repair, passwords, screen color, hardware readings and Windows repair.",
    "Text and documents": "Edit text, draw diagrams in plain text, clean up notes and hide private details.",
}

JINJA_GLOBALS = {"dict": dict}
JINJA_FILTERS = {
    "first_picks": first,
    "picks": picks,
    "python_version": python_version,
    "long_date": long_date,
    "run_lines": run_lines,
}

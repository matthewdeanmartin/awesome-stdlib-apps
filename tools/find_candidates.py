"""Find other people's stdlib-only tkinter apps, for a person to review.

1. Search GitHub (needs the gh command), other code hosts, PyPI, Software Heritage
   and SourceForge with the queries in candidates.toml.
2. Clone each result and read its imports. Nothing runs yet.
3. Open the ones with no third-party imports in the check_apps.py container.

Writes spec/candidates.md, and .cache/review/index.html with screenshots. It adds
nothing to the directory: a person copies an app into community.toml.
"""

import argparse
import ast
import html
import json
import re
import subprocess
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor

import check_apps
import forges
from check_apps import CACHE, ROOT

REVIEW = CACHE / "review"
NOT_THE_APP = {"test", "tests", "testing", "example", "examples", "docs", "doc", "scripts", "tools", "build", "dist", "packaging"}
LOOKED_AT = ROOT / "data" / "looked_at.json"
WINDOWS_CALL = re.compile(r"\b(windll|WinDLL|WINFUNCTYPE|oledll)\b|^\s*(import|from) (winreg|winsound|msvcrt|_winapi)\b")
PLACES = ("github", "forges", "archive", "pypi", "sourceforge")
# The first match wins, so the longer names come first.
LICENSES = [
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"), ("LGPL-3.0", r"GNU LESSER GENERAL PUBLIC LICENSE\s+Version 3"),
    ("LGPL-2.1", r"GNU LESSER GENERAL PUBLIC LICENSE"), ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE\s+Version 3"),
    ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE\s+Version 2"), ("Apache-2.0", r"Apache License\s+Version 2\.0"),
    ("MPL-2.0", r"Mozilla Public License,? (Version|v\.) ?2\.0"), ("EUPL-1.2", r"European Union Public Licen[cs]e\s+v\. ?1\.2"),
    ("CC0-1.0", r"CC0 1\.0 Universal"), ("Unlicense", r"This is free and unencumbered software"),
    ("WTFPL", r"DO WHAT THE FUCK YOU WANT"), ("ISC", r"Permission to use, copy, modify, and(/or)? distribute this software"),
    ("MIT", r"Permission is hereby granted, free of charge"), ("BSD-3-Clause", r"Redistribution and use in source[\s\S]*Neither the name"),
    ("BSD-2-Clause", r"Redistribution and use in source"), ("Zlib", r"provided 'as-is', without any express or implied"),
]


def github(path):
    done = subprocess.run(["gh", "api", path], capture_output=True, encoding="utf-8", check=False)
    if done.returncode:
        print(f"  GitHub refused {path[:70]}: {done.stderr.strip()[:100]}", file=sys.stderr)
        return {}
    return json.loads(done.stdout)


def search_github(settings):
    found = {}
    for query in settings["searches"]:
        words = re.sub(r"\s+", "+", f"{query} language:python fork:false pushed:>{settings['pushed_after']}").replace('"', "%22")
        for page in (1, 2):
            items = github(f"search/repositories?q={words}&sort=stars&per_page=100&page={page}").get("items", [])
            found.update((repo["full_name"], forges.from_github(repo)) for repo in items)
            time.sleep(2.5)  # GitHub allows 30 searches a minute
            if len(items) < 100:
                break
    return list(found.values())


def search(settings, places):
    """Return the repositories worth cloning, by name."""
    hosts = {forge["host"]: forge["kind"] for forge in settings["forge"]}
    since = settings["pushed_after"]
    repos, addresses = [], {check_apps.repo_page(name) for name in settings["also"]}
    if "github" in places:
        repos += search_github(settings)
    if "forges" in places:
        for host, kind in hosts.items():
            found = forges.SEARCH[kind](host, settings["forge_searches"], since)
            print(f"  {len(found):4} from {host}", flush=True)
            repos += found
    if "archive" in places:
        addresses |= forges.software_heritage(settings["archive_searches"])
    if "pypi" in places:
        addresses |= forges.pypi(settings["pypi_names"], since)
    if "sourceforge" in places:
        repos += forges.sourceforge(settings["sourceforge_searches"], since)

    listed = {app.get("page", app["repo"]).removesuffix(".git").lower() for app in check_apps.read_apps()}
    turned_down = {check_apps.repo_page(name).lower() for name in settings["skip"]}
    mirrored = {forges.split_address(url)[1] for url in listed}  # the same owner and name on another host
    seen = listed | turned_down | {repo["html_url"].lower() for repo in repos}
    addresses = sorted(url for url in addresses if url.removesuffix(".git").lower() not in seen)
    print(f"  {len(addresses)} addresses to look up", flush=True)
    with ThreadPoolExecutor(4) as pool:
        repos += [repo for repo in pool.map(lambda url: forges.lookup(url, hosts), addresses) if repo]
    return {
        repo["full_name"]: repo for repo in sorted(repos, key=lambda repo: repo["full_name"].lower())
        if repo["html_url"].lower().rstrip("/") not in listed | turned_down
        and repo["clone_url"].startswith("https://")
        and forges.split_address(repo["html_url"].lower())[1] not in mirrored
        and not repo["archived"] and not repo["fork"]
        and (repo.get("language") or "Python") == "Python"
        and repo["pushed"] >= since
        and (repo["license"] or repo["host"] != "github.com")  # other hosts often don't say, so look in the clone
        and repo.get("size", 0) < settings["max_megabytes"] * 1024
        and not re.match(r"https://(github|gitlab)\.com/matthewdeanmartin/", repo["html_url"].lower())
    }


def find_license(folder):
    """Name the license in a clone. "" if there is none: then nobody may copy or change it."""
    files = [path for path in folder.iterdir() if path.is_file()]
    for path in files:
        if re.match(r"(licen[cs]e|copying|unlicense)", path.name, re.IGNORECASE):
            text = path.read_text(encoding="utf-8", errors="replace")
            return next((name for name, words in LICENSES if re.search(words, text, re.IGNORECASE)), "see " + path.name)
    for path in files:
        if path.name == "pyproject.toml":
            stated = re.search(r"""^license\s*=\s*(?:\{\s*text\s*=\s*)?["']([^"']+)""", path.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
            if stated:
                return stated[1]
    return ""


def app_files(folder):
    """The Python files that belong to the app, leaving out tests and build scripts."""
    for path in sorted(folder.rglob("*.py")):
        parts = path.relative_to(folder).parts
        if NOT_THE_APP.isdisjoint(part.lower() for part in parts[:-1]) and not re.match(r"(test_|setup\.py|conftest|build)", parts[-1]):
            yield path


def as_module(path, folder):
    """How to start a file that is inside a package, or None. The package may be in a folder such as "src"."""
    top = path.parent
    while top != folder and (top / "__init__.py").exists():
        top = top.parent
    parts = path.relative_to(top).with_suffix("").parts
    if len(parts) == 1:
        return None
    start = {"module": ".".join(parts[:-1] if parts[-1] == "__main__" else parts)}
    return start if top == folder else {**start, "folder": top.relative_to(folder).as_posix()}


def read_source(folder):
    """Read the code without running it: imports, size, and files that open a window."""
    local = {path.stem for path in folder.rglob("*.py")} | {path.name for path in folder.rglob("*") if path.is_dir()}
    third_party, starts, lines, uses_tkinter = set(), [], 0, False
    for path in app_files(folder):
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError):
            continue
        lines += text.count("\n")
        uses_tkinter |= bool(re.search(r"^\s*(import|from) tkinter\b", text, re.MULTILINE))
        third_party |= check_apps.third_party_imports(tree, local).keys()
        name = path.relative_to(folder).as_posix()
        module = as_module(path, folder)
        if path.name == "__main__.py" and (module or name.count("/") == 1):
            module = module or {"module": path.parent.name}
            starts.append((module["module"].count("."), module))
        elif "__main__" in text and re.search(r"\bmainloop\(|\bmain\(", text) and "tkinter" in text:
            depth = name.count("/")
            likely = path.stem.lower() in {"main", "app", "gui", "run", folder.name.split("__")[-1].lower()}
            if module:
                starts.append((1 + module["module"].count(".") * 2 + (not likely), module))
            starts.append((1 + depth * 2 + (not likely), {"script": name}))
        elif re.search(r"^\w+\.mainloop\(", text, re.MULTILINE):
            starts.append((4 + name.count("/"), {"script": name}))
        elif re.search(r"^if __name__ ==", text, re.MULTILINE) and path.stem.lower() in {"main", "app", "gui", "run"}:
            starts.append((5 + name.count("/"), module or {"script": name}))  # the window is made in another file
    starts.sort(key=lambda start: start[0])
    return {"third_party": sorted(third_party), "lines": lines, "starts": [start for _, start in starts[:4]], "tkinter": uses_tkinter}


def windows_call(folder):
    """Where the code first uses something only Windows has, or "". A hint: the call may be guarded."""
    for path in app_files(folder):
        for number, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
            if WINDOWS_CALL.search(line) and not line.lstrip().startswith("#"):
                return f"{path.relative_to(folder).as_posix()}:{number}"
    return ""


def failure(error, folder):
    """Say how sure we are that an app that didn't open is for Windows only."""
    if re.search(r"windll|WinDLL|WINFUNCTYPE|winreg|winsound|msvcrt|only.{0,20}Windows|Windows.{0,10}only", error):
        return "needs Windows"
    return "may need Windows" if windows_call(folder) else "did not open"


def read_looked_at():
    return json.loads(LOOKED_AT.read_text(encoding="utf-8")) if LOOKED_AT.exists() else {}


def remember(results, today):
    """Record what was looked at and not listed, so that the next search can pass over it."""
    seen = read_looked_at()
    for item in results:
        if item["status"] in ("opens", "could not clone", "could not check"):
            continue  # a person decides about the first, and the others are worth another try
        entry = {"status": item["status"], "checked": today}
        if item["status"] == "needs packages":
            entry["why"] = ", ".join(item["third_party"][:5])
        elif item.get("error"):
            entry["why"] = item["error"][:120]
        if item.get("windows_call"):
            entry["windows_call"] = item["windows_call"]
        seen[item["full_name"]] = entry
    LOOKED_AT.write_text(
        json.dumps(dict(sorted(seen.items(), key=lambda entry: entry[0].lower())), indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8", newline="\n",
    )


def examine(name, repo, settings, timeout):
    """Clone, read, and if the imports are clean, open it in the container."""
    app = {"name": check_apps.repo_name(name), "repo": repo["clone_url"]}
    found = {**repo, "status": "", "command": "", "error": "", "lines": 0}
    try:
        check_apps.clone(app)
    except subprocess.SubprocessError:
        return {**found, "status": "could not clone"}
    folder = CACHE / "clones" / app["name"]
    found["license"] = repo["license"] or find_license(folder)
    if not found["license"]:
        return {**found, "status": "no license"}
    found.update(read_source(folder))
    if not found["tkinter"]:
        return {**found, "status": "not tkinter"}
    if found["third_party"]:
        return {**found, "status": "needs packages"}
    if found["lines"] < settings["min_lines"]:
        return {**found, "status": "too small"}
    if not found["starts"]:
        return {**found, "status": "no way to start it found"}
    flags = [{**start, "args": [flag]} for start in found["starts"][:2] for flag in ("gui", "--gui")]  # some open a window only if asked
    for start in [*found["starts"], *flags]:
        attempt = {**app, **start}
        run = check_apps.launch_in_docker(attempt, folder, timeout)
        found["command"] = check_apps.command(attempt)
        found["start"] = start
        if run["opened"]:
            check_apps.save_screenshot(run, REVIEW / f"{app['name']}.png")
            return {**found, "status": "opens", "title": run["title"], "widgets": run["widgets"], "dialogs": run["dialogs"]}
        found["error"] = found["error"] or " ".join((run["errors"] or ["no window"])[0].split())
    return {**found, "status": failure(found["error"], folder), "windows_call": windows_call(folder)}


def cell(text, limit=110):
    text = " ".join(str(text or "").split()).replace("|", "\\|")
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def write_report(results, today):
    opens = sorted((item for item in results if item["status"] == "opens"), key=lambda item: -item["stars"])
    failed = sorted((item for item in results if item["status"] in ("did not open", "needs Windows", "may need Windows")), key=lambda item: -item["stars"])
    counts = {status: sum(item["status"] == status for item in results) for status in sorted({item["status"] for item in results})}
    lines = [
        "# Candidates to review", "",
        f"Written by `make find-apps` on {today}. Nothing here is in the directory yet.", "",
        "They are other people's apps, found by searching GitHub and other hosts. The code has no third-party imports outside a `try` or a",
        "function, and has a license. **Opens** means a window appeared in a Linux container with no packages and no network.",
        "Nobody has read the code or tried the features. `.cache/review/index.html` shows a picture of each one.", "",
        "Descriptions are the authors' own words.", "",
        f"Looked at {len(results)}: " + ", ".join(f"{count} {status}" for status, count in counts.items()) + ".", "",
        f"## Opens ({len(opens)})", "",
        "| App | Stars | Lines | License | Description | Command |", "| --- | --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| [{cell(item['full_name'])}]({item['html_url']}) | {item['stars']} | {item['lines']} | {item['license']} "
        f"| {cell(item['description'])} | `{cell(item['command'])}` |" for item in opens
    ]
    lines += [
        "", f"## Did not open ({len(failed)})", "",
        "Many are for Windows only, which this container can't test. The error is from the first file tried.", "",
        "| App | Stars | Error |", "| --- | --- | --- |",
    ]
    lines += [f"| [{cell(item['full_name'])}]({item['html_url']}) | {item['stars']} | {cell(item['error'])} |" for item in failed]
    (ROOT / "spec" / "candidates.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    cards = "".join(
        f"<article><h2><a href='{html.escape(item['html_url'])}'>{html.escape(item['full_name'])}</a></h2>"
        f"<p>{html.escape(item['description'] or '')}</p><p>{item['stars']} stars, {item['lines']} lines, "
        f"{html.escape(item['license'])}, {item['widgets']} widgets</p>"
        f"<img loading='lazy' alt='' src='{check_apps.repo_name(item['full_name'])}.png'></article>" for item in opens
    )
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / "index.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Candidates to review</title><style>body{font:16px system-ui;margin:2rem}"
        "main{display:grid;grid-template-columns:repeat(auto-fill,minmax(26rem,1fr));gap:2rem}h2{font-size:1.1rem}"
        f"img{{max-width:100%;border:1px solid #999}}</style><h1>{len(opens)} candidates to review</h1><main>{cards}</main>",
        encoding="utf-8",
    )
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--timeout", type=int, default=30, help="seconds to wait for each window")
    parser.add_argument("--jobs", type=int, default=4, help="apps to check at once")
    parser.add_argument("--in", dest="places", nargs="+", choices=PLACES, default=PLACES, help="where to look; everywhere if left out")
    parser.add_argument("--again", action="store_true", help="use the last search instead of searching again")
    parser.add_argument("--everything", action="store_true", help="look again at apps in data/looked_at.json that haven't changed")
    options = parser.parse_args()
    settings = tomllib.loads((ROOT / "candidates.toml").read_text(encoding="utf-8"))
    check_apps.build_image()
    REVIEW.mkdir(parents=True, exist_ok=True)
    saved = REVIEW / "found.json"
    if options.again:
        repos = json.loads(saved.read_text(encoding="utf-8"))
    else:
        repos = search(settings, options.places)
        saved.write_text(json.dumps(repos, indent=1, ensure_ascii=False), encoding="utf-8")
    if not options.everything:
        seen = read_looked_at()
        repos = {name: repo for name, repo in repos.items() if name not in seen or repo["pushed"] > seen[name]["checked"]}
    print(f"{len(repos)} repositories to look at", flush=True)

    def work(entry):
        name, repo = entry
        try:
            result = examine(name, repo, settings, options.timeout)
        except (OSError, ValueError, RecursionError) as error:
            result = {**repo, "status": "could not check", "error": str(error)[:200]}
        print(f"{result['status']:26} {name}", flush=True)
        return result

    with ThreadPoolExecutor(options.jobs) as pool:
        results = list(pool.map(work, repos.items()))
    REVIEW.mkdir(parents=True, exist_ok=True)
    (REVIEW / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    remember(results, time.strftime("%Y-%m-%d"))
    print(write_report(results, time.strftime("%Y-%m-%d")))


if __name__ == "__main__":
    main()

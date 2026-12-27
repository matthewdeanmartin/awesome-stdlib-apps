"""Find other people's stdlib-only tkinter apps on GitHub, for a person to review.

1. Search GitHub with the queries in candidates.toml (needs the gh command).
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
from check_apps import CACHE, ROOT

REVIEW = CACHE / "review"
NOT_THE_APP = {"test", "tests", "testing", "example", "examples", "docs", "doc", "scripts", "tools", "build", "dist", "packaging"}
FIELDS = "full_name,description,stargazers_count,pushed_at,size,license,clone_url,html_url,archived"


def github(path):
    done = subprocess.run(["gh", "api", path], capture_output=True, encoding="utf-8", check=False)
    if done.returncode:
        print(f"  GitHub refused {path[:70]}: {done.stderr.strip()[:100]}", file=sys.stderr)
        return {}
    return json.loads(done.stdout)


def search(settings):
    """Return the repositories worth cloning, by name."""
    found = {}
    for query in settings["searches"]:
        words = re.sub(r"\s+", "+", f"{query} language:python fork:false pushed:>{settings['pushed_after']}").replace('"', "%22")
        for page in (1, 2):
            items = github(f"search/repositories?q={words}&sort=stars&per_page=100&page={page}").get("items", [])
            found.update((repo["full_name"], repo) for repo in items)
            time.sleep(2.5)  # GitHub allows 30 searches a minute
            if len(items) < 100:
                break
    for name in settings["also"]:
        if repo := github(f"repos/{name}"):
            found[repo["full_name"]] = repo
    listed = {app["repo"].lower() for app in check_apps.read_apps()}
    return {
        name: {key: repo.get(key) for key in FIELDS.split(",")}
        for name, repo in sorted(found.items())
        if name not in settings["skip"]
        and not repo["archived"]
        and repo["license"]  # no license means nobody may copy or change it
        and repo["size"] < settings["max_megabytes"] * 1024
        and f"https://github.com/{name.lower()}.git" not in listed
        and not name.lower().startswith("matthewdeanmartin/")
    }


def app_files(folder):
    """The Python files that belong to the app, leaving out tests and build scripts."""
    for path in sorted(folder.rglob("*.py")):
        parts = path.relative_to(folder).parts
        if NOT_THE_APP.isdisjoint(part.lower() for part in parts[:-1]) and not re.match(r"(test_|setup\.py|conftest|build)", parts[-1]):
            yield path


def read_source(folder):
    """Read the code without running it: imports, size, and files that open a window."""
    local = {path.stem for path in folder.rglob("*.py")} | {path.name for path in folder.rglob("*") if path.is_dir()}
    third_party, starts, lines = set(), [], 0
    for path in app_files(folder):
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError):
            continue
        lines += text.count("\n")
        third_party |= check_apps.third_party_imports(tree, local).keys()
        name = path.relative_to(folder).as_posix()
        if path.name == "__main__.py" and len(path.relative_to(folder).parts) == 2:
            starts.append((0, {"module": path.parent.name}))
        elif "__main__" in text and re.search(r"\bmainloop\(|\bmain\(", text) and "tkinter" in text:
            depth = name.count("/")
            likely = path.stem.lower() in {"main", "app", "gui", "run", folder.name.split("__")[-1].lower()}
            starts.append((1 + depth * 2 + (not likely), {"script": name}))
        elif re.search(r"^\w+\.mainloop\(", text, re.MULTILINE):
            starts.append((4 + name.count("/"), {"script": name}))
    starts.sort(key=lambda start: start[0])
    return {"third_party": sorted(third_party), "lines": lines, "starts": [start for _, start in starts[:3]]}


def examine(name, repo, settings, timeout):
    """Clone, read, and if the imports are clean, open it in the container."""
    app = {"name": name.replace("/", "__"), "repo": repo["clone_url"]}
    found = {**repo, "license": repo["license"]["spdx_id"], "status": "", "command": "", "error": ""}
    try:
        check_apps.clone(app)
    except subprocess.CalledProcessError:
        return {**found, "status": "could not clone"}
    folder = CACHE / "clones" / app["name"]
    found.update(read_source(folder))
    if found["third_party"]:
        return {**found, "status": "needs packages"}
    if found["lines"] < settings["min_lines"]:
        return {**found, "status": "too small"}
    if not found["starts"]:
        return {**found, "status": "no way to start it found"}
    for start in found["starts"]:
        attempt = {**app, **start}
        run = check_apps.launch_in_docker(attempt, folder, timeout)
        found["command"] = check_apps.command(attempt)
        if run["opened"]:
            check_apps.save_screenshot(run, REVIEW / f"{app['name']}.png")
            return {**found, "status": "opens", "title": run["title"], "widgets": run["widgets"], "dialogs": run["dialogs"]}
        found["error"] = found["error"] or " ".join((run["errors"] or ["no window"])[0].split())
    return {**found, "status": "did not open"}


def cell(text, limit=110):
    text = " ".join(str(text or "").split()).replace("|", "\\|")
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def write_report(results, today):
    opens = sorted((item for item in results if item["status"] == "opens"), key=lambda item: -item["stargazers_count"])
    failed = sorted((item for item in results if item["status"] == "did not open"), key=lambda item: -item["stargazers_count"])
    counts = {status: sum(item["status"] == status for item in results) for status in sorted({item["status"] for item in results})}
    lines = [
        "# Candidates to review", "",
        f"Written by `make find-apps` on {today}. Nothing here is in the directory yet.", "",
        "They are other people's apps, found by searching GitHub. The code has no third-party imports outside a `try` or a",
        "function, and has a license. **Opens** means a window appeared in a Linux container with no packages and no network.",
        "Nobody has read the code or tried the features. `.cache/review/index.html` shows a picture of each one.", "",
        "Descriptions are the authors' own words.", "",
        f"Looked at {len(results)}: " + ", ".join(f"{count} {status}" for status, count in counts.items()) + ".", "",
        f"## Opens ({len(opens)})", "",
        "| App | Stars | Lines | License | Description | Command |", "| --- | --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| [{cell(item['full_name'])}]({item['html_url']}) | {item['stargazers_count']} | {item['lines']} | {item['license']} "
        f"| {cell(item['description'])} | `{cell(item['command'])}` |" for item in opens
    ]
    lines += [
        "", f"## Did not open ({len(failed)})", "",
        "Many are for Windows only, which this container can't test. The error is from the first file tried.", "",
        "| App | Stars | Error |", "| --- | --- | --- |",
    ]
    lines += [f"| [{cell(item['full_name'])}]({item['html_url']}) | {item['stargazers_count']} | {cell(item['error'])} |" for item in failed]
    (ROOT / "spec" / "candidates.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    cards = "".join(
        f"<article><h2><a href='{html.escape(item['html_url'])}'>{html.escape(item['full_name'])}</a></h2>"
        f"<p>{html.escape(item['description'] or '')}</p><p>{item['stargazers_count']} stars, {item['lines']} lines, "
        f"{html.escape(item['license'])}, {item['widgets']} widgets</p>"
        f"<img loading='lazy' alt='' src='{item['full_name'].replace('/', '__')}.png'></article>" for item in opens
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
    options = parser.parse_args()
    settings = tomllib.loads((ROOT / "candidates.toml").read_text(encoding="utf-8"))
    check_apps.build_image()
    repos = search(settings)
    print(f"{len(repos)} repositories to look at", flush=True)

    def work(entry):
        name, repo = entry
        try:
            result = examine(name, repo, settings, options.timeout)
        except (OSError, ValueError, RecursionError) as error:
            result = {**repo, "license": "", "status": "could not check", "error": str(error)[:200]}
        print(f"{result['status']:26} {name}", flush=True)
        return result

    with ThreadPoolExecutor(options.jobs) as pool:
        results = list(pool.map(work, repos.items()))
    print(write_report(results, time.strftime("%Y-%m-%d")))


if __name__ == "__main__":
    main()

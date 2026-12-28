"""Check which apps in apps.toml run from a plain git clone.

Clones each app, opens its window with a Python that has no packages installed,
and checks whether the README explains running from a clone and the extras.
Writes data/results.json, data/REPORT.md and data/screenshots/.

Apps run in a Docker container with a virtual screen, no network, no access to
this computer's files and no privileges. "--local" opens them on this computer
instead, and refuses any app that isn't marked "trusted = true".
"""

import argparse
import ast
import base64
import datetime
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tomllib
import uuid
import venv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
DRIVER = ROOT / "tools" / "drive.py"
IMAGE = "stdlib-app-check"
PNG = b"\x89PNG\r\n\x1a\n"
SECRET_ENV = re.compile(r"^(AWS|PYTHON|VIRTUAL_ENV|GIT_|GH_)|TOKEN|SECRET|PASSW|API_?KEY", re.IGNORECASE)
NEEDS_INDEX = re.compile(r"\b(uv (sync|run|pip)|pip install|poetry install|pipx)\b")
CODE_BLOCK = re.compile(r"^```[^\n]*\n(.*?)^```", re.MULTILINE | re.DOTALL)


def clone(app):
    """Clone the app, or bring an old clone up to date. Returns the commit."""
    target = CACHE / "clones" / app["name"]
    if target.exists():
        subprocess.run(["git", "-C", target, "fetch", "-q", "--depth", "1", "origin", "HEAD"], check=True)
        subprocess.run(["git", "-C", target, "reset", "-q", "--hard", "FETCH_HEAD"], check=True)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        # A missing repository asks for a password on some hosts: fail instead of waiting.
        quiet = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"}
        run = ["git", "clone", "-q", "--depth", "1", "--", app["repo"], target]
        subprocess.run(run, check=True, timeout=300, env=quiet)
    return subprocess.check_output(["git", "-C", target, "rev-parse", "--short", "HEAD"], text=True).strip()


def bare_python():
    """Return a Python with no packages, not even pip."""
    folder = CACHE / "venvs" / "{}.{}".format(*sys.version_info)
    python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.create(folder, with_pip=False)
    return python


def clean_environment(app):
    """Point the app at an empty home folder and drop credentials."""
    home = CACHE / "home" / app["name"]
    shutil.rmtree(home, ignore_errors=True)  # old state would change the result
    roaming, local = home / "AppData" / "Roaming", home / "AppData" / "Local"
    roaming.mkdir(parents=True, exist_ok=True)
    local.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items() if not SECRET_ENV.search(key)}
    env.update(HOME=str(home), USERPROFILE=str(home), APPDATA=str(roaming), LOCALAPPDATA=str(local))
    env.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    env.update(app.get("env", {}))
    return env


def target(app):
    """What to run: a script such as "main.py", or a module for "python -m"."""
    return [app.get("script") or app["module"], *app.get("args", [])]


def command(app):
    words = ["python", *([] if "script" in app else ["-m"]), *target(app)]
    return " ".join(f'"{word}"' if re.search("[ ']", word) else word for word in words)


def repo_page(repo):
    """The web page of a repository written as "owner/name" (on GitHub) or as a whole address."""
    return repo if repo.startswith("https://") else f"https://github.com/{repo}"


def repo_name(repo):
    """A name for files: owner__repo, with the host in front if it isn't GitHub."""
    return re.sub(r"[^\w.-]+", "__", repo.removeprefix("https://")).strip("_")


def read_apps():
    """Our own apps, then other people's, which are named owner__repo."""
    apps = tomllib.loads((ROOT / "apps.toml").read_text(encoding="utf-8"))["app"]
    for app in tomllib.loads((ROOT / "community.toml").read_text(encoding="utf-8"))["app"]:
        page = repo_page(app["repo"])
        apps.append({**app, "name": repo_name(app["repo"]), "page": page, "repo": app.get("clone_url", page + ".git"), "trusted": False})
    return apps


def build_image():
    subprocess.run(["docker", "build", "-q", "-t", IMAGE, ROOT / "tools"], check=True, stdout=subprocess.DEVNULL)


def launch_in_docker(app, top, timeout):
    """Open the app in a locked-down container."""
    name = f"{IMAGE}-{uuid.uuid4().hex[:12]}"
    limits = [
        "--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--pids-limit=256", "--memory=1g", "--cpus=2",
        "--tmpfs=/work:mode=1777,size=512m", "--tmpfs=/tmp:mode=1777,size=64m",
        f"--volume={top}:/src:ro",
    ]
    variables = [f"--env={key}={value}" for key, value in app.get("env", {}).items()]
    run = ["docker", "run", "--rm", "--init", f"--name={name}", *limits, *variables, IMAGE, app.get("folder", "."), *target(app)]
    try:
        return read_result(run, timeout)
    finally:
        subprocess.run(["docker", "kill", name], capture_output=True, check=False)


def launch_here(app, top, timeout):
    """Open the app on this computer, with an empty home folder."""
    run = [str(bare_python()), str(DRIVER), *target(app)]
    return read_result(run, timeout, cwd=top / app.get("folder", "."), env=clean_environment(app))


def read_result(run, timeout, **options):
    """Run a command and return what drive.py recorded."""
    try:
        done = subprocess.run(
            run, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace",
            timeout=timeout, **options,
        )
    except subprocess.TimeoutExpired:
        return {"opened": False, "missing": [], "errors": [f"no window after {timeout} seconds"]}
    for line in reversed(done.stdout.splitlines()):
        if line.startswith("@@"):
            return json.loads(line[2:])
    return {"opened": False, "missing": [], "errors": [done.stderr[-300:] or f"exit code {done.returncode}"]}


def save_screenshot(run, path):
    """The picture comes from the app's container, so check it before keeping it."""
    try:
        picture = base64.b64decode(run.pop("screenshot", ""), validate=True)
    except ValueError:
        return
    width, height = struct.unpack(">II", picture[16:24]) if picture.startswith(PNG) and len(picture) > 24 else (0, 0)
    if min(width, height) > 50 and len(picture) < 2_000_000:  # an empty screen is trimmed to nothing
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(picture)


def third_party_imports(tree, local):
    """Map each module-level import with no try around it to its line, if it isn't stdlib or local."""
    found = {}

    def visit(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.Try, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if isinstance(child, ast.If) and "TYPE_CHECKING" in ast.dump(child.test):
                continue
            names = []
            if isinstance(child, ast.Import):
                names = [alias.name for alias in child.names]
            elif isinstance(child, ast.ImportFrom) and child.module and not child.level:
                names = [child.module]
            for name in {name.split(".")[0] for name in names} - sys.stdlib_module_names - local:
                found.setdefault(name, child.lineno)
            visit(child)

    visit(tree)
    return found


def unguarded_imports(folder, package):
    """Third-party imports that stop the app from starting without packages, and where they are."""
    local = {path.stem for path in folder.iterdir()}
    found = {}
    for path in sorted((folder / package).rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for name, line in third_party_imports(tree, local).items():
            found.setdefault(name, f"{path.relative_to(folder).as_posix()}:{line}")
    return dict(sorted(found.items()))


def check_readme(text, extras):
    """Say what the README explains. Wording checks, so treat them as hints."""
    from_clone = "none"
    for block in CODE_BLOCK.findall(text):
        if "git clone" in block:
            if NEEDS_INDEX.search(block):
                from_clone = "needs PyPI"
            elif re.search(r"\bpython3? ", block):
                from_clone = "yes" if re.search(r"^\s*cd ", block, re.MULTILINE) else "no cd step"
                break
    return {
        "from_clone": from_clone,
        "extras_undocumented": [
            name for name in extras if not re.search(rf"\[[\w,-]*\b{re.escape(name)}\b[\w,-]*\]|`{re.escape(name)}`", text)
        ],
    }


def read_text(*paths):
    return next((path.read_text(encoding="utf-8", errors="replace") for path in paths if path.exists()), "")


def license_name(value):
    return value.get("text", "") if isinstance(value, dict) else value


def check(app, timeout, local=False):
    in_python = app.get("in_python", False)
    top = CACHE / "clones" / app["name"]
    top.parent.mkdir(parents=True, exist_ok=True)
    if in_python:
        top.mkdir(exist_ok=True)
    commit = "" if in_python else clone(app)
    folder = top / app.get("folder", ".")
    project = tomllib.loads(read_text(folder / "pyproject.toml")).get("project", {})
    extras = sorted(project.get("optional-dependencies", {}))
    if local and not app.get("trusted"):
        raise ValueError('not run on this computer: it is not marked "trusted = true"')
    run = (launch_here if local else launch_in_docker)(app, top, timeout)
    if not run["opened"]:
        status = "fails"
    else:
        status = "hollow" if app.get("hollow") else "opens"
    screenshot = ROOT / "data" / "screenshots" / f"{app['name']}.png"
    screenshot.unlink(missing_ok=True)
    if status == "opens" and not app.get("hide_screenshot"):
        save_screenshot(run, screenshot)
    run.pop("screenshot", None)
    return {
        "name": app["name"],
        "repo": app.get("page") or app["repo"].removesuffix(".git"),
        "clone_url": app["repo"],
        "folder": app.get("folder", ""),
        "command": command(app),
        "checked": datetime.date.today().isoformat(),
        "python": run.get("python", ""),
        "platform": run.get("platform", ""),
        "license": app.get("license") or license_name(project.get("license", "")),
        "in_python": in_python,
        "commit": commit,
        "requires_python": app.get("requires_python") or project.get("requires-python", ""),
        "dependencies": project.get("dependencies", []),
        "extras": extras,
        "status": status,
        "note": app.get("note", ""),
        "run": run,
        "unguarded_imports": {} if in_python else unguarded_imports(folder, app.get("module", ".").split(".")[0]),
        "readme": None if in_python else check_readme(read_text(folder / "README.md", top / "README.md"), extras),
    }


def report(results):
    order = ["opens", "hollow", "fails"]
    lines = [
        "# Does it run from a git clone?", "",
        "Generated by `make check-apps`. Do not edit.", "",
        "- **opens**: the window opened on a Python with no packages. Features were not clicked through.",
        "- **hollow**: it opens, but the main job needs packages (marked by hand in apps.toml).",
        "- **fails**: no window.", "",
        "| App | Status | First problem | README: run from clone | Extras missing from README |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in sorted(results, key=lambda item: (order.index(item["status"]), item["name"].lower())):
        problem = (item["run"]["errors"] or [""])[0] if item["status"] == "fails" else ""
        cells = [
            f"[{item['name']}]({item['repo']})", item["status"], " ".join((problem or item["note"]).split())[:120],
            item["readme"]["from_clone"] if item["readme"] else "part of Python",
            ", ".join(item["readme"]["extras_undocumented"]) if item["readme"] else "",
        ]
        lines.append("| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*", help="only these apps; others keep their last result")
    parser.add_argument("--timeout", type=int, default=45, help="seconds to wait for each window")
    parser.add_argument("--jobs", type=int, default=4, help="apps to check at once, in Docker")
    parser.add_argument("--local", action="store_true", help="open trusted apps on this computer, not in Docker")
    options = parser.parse_args()
    if not options.local:
        build_image()

    apps = read_apps()
    known = {app["name"] for app in apps}
    if unknown := set(options.names) - known:
        parser.error(f"not in apps.toml or community.toml: {', '.join(sorted(unknown))}")

    output = ROOT / "data" / "results.json"
    results = {}
    if options.names and output.exists():
        old = json.loads(output.read_text(encoding="utf-8"))
        results = {item["name"]: item for item in old if item["name"] in known}
    broken = False

    def work(app):
        try:
            result = check(app, options.timeout, options.local)
        except (subprocess.CalledProcessError, OSError, ValueError) as error:
            print(f"ERROR    {app['name']}: {error}", file=sys.stderr, flush=True)
            return app["name"], None
        print(f"{result['status']:8} {app['name']}", flush=True)
        return app["name"], result

    with ThreadPoolExecutor(1 if options.local else options.jobs) as pool:
        for name, result in pool.map(work, [app for app in apps if not options.names or app["name"] in options.names]):
            broken |= result is None
            if result:
                results[name] = result

    ordered = sorted(results.values(), key=lambda item: item["name"].lower())
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (output.parent / "REPORT.md").write_text(report(ordered), encoding="utf-8", newline="\n")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())

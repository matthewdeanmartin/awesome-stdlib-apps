"""Search code hosts other than GitHub, and look up one repository on any of them.

Every function returns repositories in one shape: full_name, description, stars,
pushed, license (an SPDX name, or "" if the host doesn't say), clone_url, html_url.
Full names are "owner/name" for GitHub and the whole address for other hosts.
"""

import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

AGENT = "stdlib-app-finder/1"
refused = set()  # hosts that said they are too busy; don't ask them again in this run. Search is often limited on its own.
SOURCE_LABEL = re.compile(r"source|repo|code|home|git", re.IGNORECASE)


def fetch(url, accept="application/json", tries=3):
    """Get a page as text, or "" if the host refuses. Waits when it says it is busy."""
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": accept})
    problem, host = "", (urllib.parse.urlsplit(url).hostname, "/search?" in url)
    if host in refused:
        return ""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                return reply.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            problem = str(error)
            if error.code not in (429, 502, 503):
                break
            if attempt == tries - 1:
                refused.add(host)
                break
            wait = error.headers.get("Retry-After") or ""
            time.sleep(min(int(wait), 120) if wait.isdigit() else 30)
        except (OSError, ValueError) as error:
            problem = str(error)
            break
    if not re.search("40[14]|410", problem):  # private or gone
        print(f"  no answer from {url[:90]}: {problem[:80]}", file=sys.stderr, flush=True)
    return ""


def fetch_json(url, empty):
    try:
        found = json.loads(fetch(url) or "null")
    except ValueError:  # some hosts answer with a "checking your browser" page
        print(f"  not JSON: {url[:90]}", file=sys.stderr, flush=True)
        return empty
    return found if isinstance(found, type(empty)) else empty


def quote(text):
    return urllib.parse.quote(text, safe="")


def split_address(url):
    """Return (host, path) of a repository page or clone address. ("", "") if it isn't a plain https one."""
    parts = urllib.parse.urlsplit(url.strip())
    path = re.split(r"/-/|/(?:src|tree|blob|issues|releases|wiki)(?:/|$)", parts.path)[0].strip("/").removesuffix(".git")
    if parts.scheme not in ("http", "https") or not re.fullmatch(r"[\w.-]+(/[\w.~+-]+)+", path):
        return "", ""
    return (parts.hostname or "").removeprefix("www."), path


# GitLab

def gitlab_repo(host, item):
    license_ = (item.get("license") or {}).get("key", "")
    return {
        "full_name": item["web_url"], "description": item.get("description"), "stars": item.get("star_count", 0),
        "pushed": (item.get("last_activity_at") or "")[:10], "license": "" if license_ == "other" else license_,
        "clone_url": item["http_url_to_repo"], "html_url": item["web_url"], "fork": "forked_from_project" in item,
        "archived": item.get("archived", False), "host": host,
    }


def gitlab_search(host, searches, pushed_after):
    found = {}
    # Anonymous callers can't ask for the license here; the clone shows it.
    queries = [f"search={quote(words)}" for words in searches] + ["topic=tkinter"]
    for query in queries:
        for page in range(1, 11):
            items = fetch_json(
                f"https://{host}/api/v4/projects?{query}&with_programming_language=Python"
                f"&last_activity_after={pushed_after}T00:00:00Z&order_by=id&per_page=100&page={page}", [])
            found.update((item["web_url"], gitlab_repo(host, item)) for item in items)
            time.sleep(1)
            if len(items) < 100:
                break
    return list(found.values())


# Forgejo and Gitea

def gitea_repo(host, item):
    return {
        "full_name": item["html_url"], "description": item.get("description"), "stars": item.get("stars_count", 0),
        "pushed": (item.get("updated_at") or "")[:10], "license": "", "clone_url": item["clone_url"],
        "html_url": item["html_url"], "fork": item.get("fork", False), "archived": item.get("archived", False),
        "language": item.get("language", ""), "host": host,
    }


def gitea_search(host, searches, _pushed_after):
    found = {}
    for query in [f"q={quote(words)}&includeDesc=true" for words in searches] + ["q=tkinter&topic=true"]:
        for page in range(1, 11):
            reply = fetch_json(f"https://{host}/api/v1/repos/search?{query}&limit=50&page={page}", {})
            items = reply.get("data") or []
            found.update((item["html_url"], gitea_repo(host, item)) for item in items)
            time.sleep(2)
            if len(items) < 50:
                break
    return [repo for repo in found.values() if repo["language"] in ("Python", "", None)]


SEARCH = {"gitlab": gitlab_search, "gitea": gitea_search}


# One repository

def lookup(url, kinds):
    """Describe the repository at an address, or None. "kinds" says which software each host runs."""
    host, path = split_address(url)
    kind = kinds.get(host)
    if host == "github.com":
        return github_repo("/".join(path.split("/")[:2]))
    if kind == "gitlab":
        item = fetch_json(f"https://{host}/api/v4/projects/{quote(path)}?license=true", {})
        return gitlab_repo(host, item) if "web_url" in item else None
    path = "/".join(path.split("/")[:2])
    if kind == "gitea":
        item = fetch_json(f"https://{host}/api/v1/repos/{path}", {})
        return gitea_repo(host, item) if "html_url" in item else None
    if host == "bitbucket.org":
        item = fetch_json(f"https://api.bitbucket.org/2.0/repositories/{path}", {})
        if item.get("scm") != "git":
            return None
        page = f"https://bitbucket.org/{item['full_name']}"
        return {
            "full_name": page, "description": item.get("description"), "stars": 0, "pushed": item["updated_on"][:10],
            "license": "", "clone_url": page + ".git", "html_url": page, "fork": "parent" in item, "archived": False, "host": host,
        }
    return None


def github_repo(name):
    done = subprocess.run(["gh", "api", f"repos/{name}"], capture_output=True, encoding="utf-8", check=False)
    if done.returncode:
        return None
    return from_github(json.loads(done.stdout))


def from_github(item):
    license_ = (item.get("license") or {}).get("spdx_id") or ""
    return {
        "full_name": item["full_name"], "description": item["description"], "stars": item["stargazers_count"],
        "pushed": (item["pushed_at"] or "")[:10], "license": license_, "clone_url": item["clone_url"],
        "html_url": item["html_url"], "fork": item["fork"], "archived": item["archived"], "size": item["size"], "host": "github.com",
    }


# Indexes that point at repositories on many hosts

def software_heritage(searches):
    """Addresses in the Software Heritage archive that contain all the words.

    The archive also matches the start of a word, so "gui" finds everyone called Guido. Check for whole words here.
    """
    found = set()
    for words in searches:
        items = fetch_json(f"https://archive.softwareheritage.org/api/1/origin/search/{quote(words)}/?limit=1000&visit_type=git", [])
        name = re.compile(rf"tkinter|(?<![a-z])(py)?{re.escape(words.split()[-1])}(?![a-z])", re.IGNORECASE)
        found.update(item["url"] for item in items if name.search(split_address(item["url"])[1].partition("/")[2]))
        time.sleep(1)
    return found


def pypi(name_pattern, pushed_after):
    """Repositories of PyPI packages that mention tkinter and install nothing else."""
    index = json.loads(fetch("https://pypi.org/simple/", "application/vnd.pypi.simple.v1+json"))
    names = [project["name"] for project in index["projects"] if re.search(name_pattern, project["name"], re.IGNORECASE)]
    print(f"  {len(names)} PyPI names to read", flush=True)

    def address(name):
        package = fetch_json(f"https://pypi.org/pypi/{quote(name)}/json", {})
        info = package.get("info") or {}
        text = " ".join(str(info.get(key) or "") for key in ("name", "summary", "description", "keywords"))
        needs = [need for need in info.get("requires_dist") or [] if "extra ==" not in need.replace("extra==", "extra ==")]
        newest = max((item["upload_time"] for item in package.get("urls") or []), default="")
        if needs or newest < pushed_after or not re.search(r"tkinter|\bttk\b", text, re.IGNORECASE):
            return None
        links = [url for label, url in (info.get("project_urls") or {}).items() if SOURCE_LABEL.search(label)]
        for url in [*links, info.get("home_page") or ""]:
            host, path = split_address(url)
            if path and host not in ("pypi.org", ""):
                return f"https://{host}/{path}"
        return None

    with ThreadPoolExecutor(8) as pool:
        return {url for url in pool.map(address, names) if url}


def sourceforge(searches, pushed_after):
    """Projects on SourceForge that keep their code in git there."""
    names = set()
    for words in searches:
        names.update(re.findall(r'href="/projects/([\w-]+)/', fetch(f"https://sourceforge.net/directory/?q={quote(words)}", "text/html")))
        time.sleep(3)
    found = []
    for name in sorted(names):
        project = fetch_json(f"https://sourceforge.net/rest/p/{name}", {})
        time.sleep(1)
        git = next((tool for tool in project.get("tools", []) if tool.get("name") == "git"), None)
        if not git or project.get("moved_to_url"):
            continue
        page = f"https://sourceforge.net/projects/{name}"
        stated = ((project.get("categories") or {}).get("license") or [{}])[0]
        found.append({
            "full_name": page, "description": project.get("short_description"), "stars": 0, "pushed": pushed_after,
            "license": stated.get("fullname") or "", "clone_url": f"https://git.code.sf.net/p/{name}/{git['mount_point']}", "html_url": page + "/",
            "fork": False, "archived": project.get("status") != "active", "host": "sourceforge.net",
        })
    return found

"""Write README.md, the "awesome" list, from content/apps. "--check" only says whether it is up to date."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SITE = "https://matthewdeanmartin.github.io/awesome-stdlib-apps"
FIRST = "Comes with Python"

HEAD = f"""# Awesome Stdlib Apps [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Python desktop apps that need nothing but Python. Clone one and run it: no pip, no installer, no administrator rights.

Every app here uses only the standard library and [tkinter](https://docs.python.org/3/library/tkinter.html). They are for
computers where you have Python but can't install software.

> [!WARNING]
> Nobody has reviewed the code of other people's apps. Read it before you trust an app with your files or passwords.

Each one is opened in a container with no packages before it is listed. The **[website]({SITE}/)**
has screenshots, the exact commands, and what each app can't do without extra packages.
"""

TAIL = f"""## Running an App

```bash
python -m tkinter   # a small window means you are ready
git clone https://github.com/matthewdeanmartin/pathlib_gui.git
cd pathlib_gui
python -m pathlib_gui
```

No git? Choose **Code**, then **Download ZIP**, on the app's page. [More help]({SITE}/run/).

## Contributing

Suggestions are welcome. Read the [contribution guidelines](CONTRIBUTING.md) first.
"""


def anchor(title):
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


def build():
    facts = {item["name"]: item for item in json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))}
    groups, picks = {}, []
    for path in [*(ROOT / "content" / "apps").glob("*.md"), *(ROOT / "content" / "community").glob("*.md")]:
        fields = dict(re.findall(r"^(\w+): (.+)$", path.read_text(encoding="utf-8").split("\n\n", 1)[0], re.MULTILINE))
        description = re.sub(r"(__\w+__\.py)", r"`\1`", fields["Description"])
        entry = f"- [{fields['Title']}]({facts[fields['App']]['repo']}) - {description}"
        if facts[fields["App"]]["in_python"]:
            entry += f" Run `{facts[fields['App']]['command']}`."
        groups.setdefault(fields["Category"], []).append(entry)
        if "Pick" in fields:
            picks.append((int(fields["Pick"]), entry))
    titles = sorted(groups, key=lambda title: (title != FIRST, title))
    parts = [HEAD, "## Contents\n\n" + "".join(f"- [{title}](#{anchor(title)})\n" for title in ["Picks", *titles, "Running an App"])]
    parts.append("## Picks\n\n" + "\n".join(entry for _, entry in sorted(picks)) + "\n")
    parts += [f"## {title}\n\n" + "\n".join(sorted(groups[title], key=str.lower)) + "\n" for title in titles]
    return "\n".join([*parts, TAIL])


def main():
    text = build()
    if "--check" in sys.argv:
        if README.read_text(encoding="utf-8") != text:
            print('README.md is out of date: run "make readme"')
            return 1
        return 0
    README.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

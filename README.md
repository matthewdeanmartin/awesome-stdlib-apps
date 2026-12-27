# Awesome Stdlib Apps [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Python desktop apps that need nothing but Python. Clone one and run it: no pip, no installer, no administrator rights.

Every app here uses only the standard library and [tkinter](https://docs.python.org/3/library/tkinter.html). They are for
computers where you have Python but can't install software.

Each one is opened in a container with no packages before it is listed. The **[website](https://matthewdeanmartin.github.io/awesome-stdlib-apps/)**
has screenshots, the exact commands, and what each app can't do without extra packages.

## Contents

- [Comes with Python](#comes-with-python)
- [Developer tools](#developer-tools)
- [Files and web](#files-and-web)
- [Statistics and learning](#statistics-and-learning)
- [System tools](#system-tools)
- [Running an App](#running-an-app)

## Comes with Python

- [IDLE](https://github.com/python/cpython/tree/main/Lib/idlelib) - Write, run and debug Python in an editor with a shell, syntax colors and completion. It is already on your computer. Run `python -m idlelib`.
- [Turtle Demo](https://github.com/python/cpython/tree/main/Lib/turtledemo) - Browse and run turtle graphics examples, with the code beside the drawing. A quick way to see what tkinter can draw. Run `python -m turtledemo`.

## Developer tools

- [Hiss Byte Notation](https://github.com/matthewdeanmartin/hissbytenotation) - Read, convert and compare data written as Python literals, such as a printed dict. A library, a command and a desktop explorer.
- [metametameta](https://github.com/matthewdeanmartin/metametameta) - Generates a Python package's `__about__.py` from pyproject.toml, setup.cfg, setup.py and other sources, and checks it stays in sync.
- [pip-ui](https://github.com/matthewdeanmartin/pip_ui) - Run pip, build, twine, uv, poetry and other packaging tools from forms, and see the exact command each one runs.
- [tuochat](https://github.com/matthewdeanmartin/tuochat) - Chat with GitLab Duo from a window or a terminal. You choose what it sees, and it never edits your files or runs commands.

## Files and web

- [FTPLib GUI](https://github.com/matthewdeanmartin/ftplib_gui) - Browse local and remote files side by side, queue uploads and downloads, and save connection profiles, over FTP or FTPS.
- [Pathlib GUI](https://github.com/matthewdeanmartin/pathlib_gui) - Browse, preview, compare, search and archive local files, find duplicates, and undo renames and moves.
- [urllib GUI](https://github.com/matthewdeanmartin/urllib_gui) - Send HTTP requests, inspect the headers and response, and read web pages as text. Copies any request as Python or curl.

## Statistics and learning

- [Sumsmaster](https://github.com/matthewdeanmartin/sumsmaster) - Practice mental arithmetic one trick at a time. It tracks which tricks you have mastered and picks problems to match.
- [tkstatistics](https://github.com/matthewdeanmartin/tkstatistics) - Import a CSV file, run common statistical tests and draw charts. You can commit to a hypothesis before you see the result.

## System tools

- [pathkeeper](https://github.com/matthewdeanmartin/pathkeeper) - Finds broken and duplicate entries in your PATH, backs it up, and restores it after an installer breaks it.
- [safe-whale](https://github.com/matthewdeanmartin/safe_whale) - Runs command-line tools from PyPI inside locked-down containers, with commands that follow pipx.

## Running an App

```bash
python -m tkinter   # a small window means you are ready
git clone https://github.com/matthewdeanmartin/pathlib_gui.git
cd pathlib_gui
python -m pathlib_gui
```

No git? Choose **Code**, then **Download ZIP**, on the app's page. [More help](https://matthewdeanmartin.github.io/awesome-stdlib-apps/run/).

## Contributing

Suggestions are welcome. Read the [contribution guidelines](CONTRIBUTING.md) first.

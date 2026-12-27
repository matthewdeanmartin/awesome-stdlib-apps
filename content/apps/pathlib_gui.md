Title: Pathlib GUI
App: pathlib_gui
Slug: pathlib-gui
Tagline: a file manager in pure Python
Category: Files and folders
Schema: UtilitiesApplication
Docs: https://pathlib-gui.readthedocs.io/en/latest/
Description: Browse, preview, compare, search and archive local files, find duplicates, and undo renames and moves.

## What it does

- Shows files with their metadata, hashes and a preview, including JSON, TOML, CSV and SQLite files.
- Compares two files or two folders side by side.
- Opens and creates ZIP and TAR archives.
- Searches by name, content, size, date or type, and finds duplicate files.

## What packages would add

- `send2trash` moves files to the recycle bin. Without it, only permanent delete works.
- `defusedxml` adds a tree view for XML. Without it, XML opens as plain text.

## If you can install software

[Double Commander](https://doublecmd.sourceforge.io/) is a mature two-panel file manager.

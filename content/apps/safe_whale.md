Title: safe-whale
App: safe_whale
Slug: safe-whale
Tagline: run Python tools in containers
Category: System and security
Schema: DeveloperApplication
Docs: https://safe-whale.readthedocs.io/en/latest/
Description: Runs command-line tools from PyPI inside locked-down containers, with commands that follow pipx.

## What it does

- Builds a container image for a tool, then runs it or adds a command for it.
- Limits network, memory and file access for each tool.
- Shows what it would do first, with `--dry-run`.

## What else you need

The app needs no Python packages, but it needs a container engine such as Docker. Many locked-down computers don't have
one. Building an image also needs access to PyPI.

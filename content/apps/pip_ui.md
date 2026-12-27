Title: pip-ui
App: pip_ui
Slug: pip-ui
Tagline: a window for pip and 13 other packaging tools
Category: Developer tools
Schema: DeveloperApplication
Docs: https://pip-ui.readthedocs.io/en/latest/
Description: Run pip, build, twine, uv, poetry and other packaging tools from forms, and see the exact command each one runs.

## What it does

- Lists every command and option as a form, so you don't have to remember flags.
- Shows the full command before and after it runs.
- Lets you choose which Python to work on.
- Can ask before anything that removes packages or changes settings (`--safe-mode`).

## What to expect on a locked-down computer

The app opens with no packages, but it only drives other tools. `pip` usually comes with Python; the rest must already be
installed. Installing packages still needs access to PyPI or your organization's own index.

## If you can install software

The same tools work from a terminal, without this app.

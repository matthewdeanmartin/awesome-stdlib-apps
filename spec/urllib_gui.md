# urllib_gui

Opens with no packages.

## Four optional renderers have no extra

`urllib_gui/render/plugins.py` looks for `html2text`, `bs4`, `markdownify` and `inscriptis`. No extra installs them, not
even `all`. The README now explains `pipx inject`.

**Fix:** add a `renderers` extra, include it in `all`, and use it in the README.

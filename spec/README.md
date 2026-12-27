# Not quite stdlib

Problems that stop an app from running, or from being understood, as a plain `git clone`. Delete an entry when it is
fixed. `make check-apps` repeats the check and writes [data/REPORT.md](../data/REPORT.md).

## The rule

`git clone` and `pip install` are different promises:

- **From a clone,** the app opens and does its main job with only Python and tkinter.
- **From pip,** the app may install packages that make it nicer.

So a dependency in `pyproject.toml` is fine if the code copes without it.

## Open

| App | Problem | Kind |
| --- | --- | --- |
| [tuochat](tuochat.md) | A missing folder can crash the window; setup repeats forever if input is closed | bug |
| [pathkeeper](pathkeeper.md) | `backups list` crashes without `pytable_formatter` | bug |
| [ftplib_gui](ftplib_gui.md) | A package used only by tests is a user-facing extra | packaging |
| [urllib_gui](urllib_gui.md) | Four optional renderers have no extra | packaging |

## Decided

- [Apps that aren't listed](not-listed.md): their main job needs packages. Decided 2026-12-27 not to change them.
- The README clone steps, and running safe_whale and metametameta without packages, were fixed on 2026-12-27.

## Other people's apps

- [Shortlist](shortlist.md): 20 to consider first.
- [Candidates](candidates.md): everything `make find-apps` opened.

# pathkeeper

The GUI opens, and `doctor` and `backup` work, with no packages. Checked at `bdd4c68`.

## `backups list` crashes without `pytable_formatter`

```text
$ python -m pathkeeper backups list
ModuleNotFoundError: No module named 'pytable_formatter'
```

The import is in `_render_backup_listing()`, `pathkeeper/cli.py:710`. The other two callers, at lines 806 and 817, will
hit it too. `argcomplete`, `rich_argparse` and `totalhelp` are already handled when missing.

**Fix:** print plain columns when the import fails.

The README and the directory page both mention this. Remove those lines when it is fixed.

`docs/installation.md` also says Python 3.14, where `pyproject.toml` says 3.12 or newer.

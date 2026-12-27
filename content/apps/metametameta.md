Title: metametameta
App: metametameta
Slug: metametameta
Tagline: writes __about__.py from your project settings
Category: Developer tools
Schema: DeveloperApplication
Docs: https://metametameta.readthedocs.io/en/latest/
Description: Generates a Python package's __about__.py from pyproject.toml, setup.cfg, setup.py and other sources, and checks it stays in sync.

## What it does

- Reads PEP 621, Poetry, `setup.cfg`, `setup.py`, `requirements.txt` or conda metadata.
- Works out which one your project uses.
- Tells you when `__about__.py` no longer matches, which is useful in continuous integration.

## What packages would add

`rich_argparse`, `totalhelp` and `colorlog` add color and longer help in the terminal. The results are the same.

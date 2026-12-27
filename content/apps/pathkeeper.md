Title: pathkeeper
App: pathkeeper
Slug: pathkeeper
Tagline: back up and repair your PATH
Category: System tools
Schema: UtilitiesApplication
Docs: https://pathkeeper.readthedocs.io/en/latest/
Description: Finds broken and duplicate entries in your PATH, backs it up, and restores it after an installer breaks it.

## What it does

- Checks each PATH entry and explains what is wrong.
- Saves backups and restores them.
- Finds commands that should be on your PATH but aren't.

Changing the PATH for every user of a computer needs administrator rights. Changing your own doesn't.

## What packages would add

`pytable-formatter` is needed by `pathkeeper backups list` in the terminal, which fails without it. The window doesn't
need it.

## If you can install software

On Windows, [PowerToys](https://learn.microsoft.com/windows/powertoys/environment-variables) includes an environment
variable editor.

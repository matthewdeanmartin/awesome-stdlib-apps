Title: How to run an app
Slug: run
Description: Run a Python desktop app without installing it: check that you have Python and tkinter, get the code, and start it.

## Check that you have Python and tkinter

```text
python -m tkinter
```

A small window should open. If it does, close it and carry on.

- **Windows:** if `python` isn't found, try `py -m tkinter`.
- **macOS:** try `python3 -m tkinter`. Python from python.org includes tkinter; Python from Homebrew needs `python-tk`.
- **Linux:** tkinter is often a separate package, such as `python3-tk` on Debian and Ubuntu. You need administrator rights
  to add it.

Each app's page gives the oldest Python it supports. `python --version` shows yours.

## With git

Each app's page has the exact commands. They always follow this pattern:

```text
git clone https://github.com/someone/app.git
cd app
python -m app
```

## Without git {#without-git}

1. Open the app's source page and choose **Code**, then **Download ZIP**. On GitLab, choose **Code**, then
   **zip**. On Codeberg, choose the **…** menu, then **Download ZIP**.
2. Unzip the file.
3. Open a terminal in the unzipped folder. It is the one that contains `README.md`.
4. Run the last command from the app's page.

## Why not pip?

If `pip` or `pipx` works for you, use it: you get updates, a short command to type, and often extra features. Installing
with pip may add other packages. Running from a clone never does, and apps leave out or simplify what those packages
provide.

## Follow your organization's rules

An app that needs no installer is still software someone else wrote. If your workplace has rules about that, they apply
here too.

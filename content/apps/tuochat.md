Title: tuochat
App: tuochat
Slug: tuochat
Tagline: a cautious GitLab Duo Chat client
Category: Developer tools
Schema: DeveloperApplication
Docs: https://tuochat.readthedocs.io/en/latest/
Description: Chat with GitLab Duo from a window or a terminal. You choose what it sees, and it never edits your files or runs commands.
Setup: python -m tuochat init   # first time only

## What it does

- Sends only the files you attach, and warns about text that looks like a secret.
- Saves generated code with a `.check` ending, so nothing it writes can be run by accident.
- Keeps conversations in a folder and a searchable SQLite database.

## Before you start

You need a GitLab account with Duo Chat and a personal access token. `init` asks for them in the terminal, once.

## What packages would add

- `keyring` keeps the token in the operating system's keyring instead of a settings file.
- Other packages add Jira, OpenRouter models and better web page reading.

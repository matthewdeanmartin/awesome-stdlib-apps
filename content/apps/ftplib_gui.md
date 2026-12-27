Title: FTPLib GUI
App: ftplib_gui
Slug: ftplib-gui
Tagline: an FTP and FTPS client in pure Python
Category: Network and web
Schema: UtilitiesApplication
Docs: https://ftplib-gui.readthedocs.io/en/latest/
Description: Browse local and remote files side by side, queue uploads and downloads, and save connection profiles, over FTP or FTPS.

## What it does

- Connects to FTP and FTPS servers with Python's `ftplib`.
- Queues uploads and downloads.
- Saves connection profiles for reuse.

It does not support SFTP, which is a different protocol.

## What packages would add

- `keyring` saves passwords. Without it, you type them each time.
- `pyftpdlib` adds a test server you can run on your own computer.

## If you can install software

[FileZilla](https://filezilla-project.org/) and [WinSCP](https://winscp.net/) also support SFTP.

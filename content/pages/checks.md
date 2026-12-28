Title: How apps are checked
Slug: checks
Description: Every listed app is opened in a container whose Python has no packages installed. What that check covers, and what it doesn't.

A script clones each app and starts it in a container. The Python there has no packages, not even pip, and there is no
network. The app is listed only if its window opens. The container has a virtual screen, which is where the pictures on
this site come from.

## What the check covers

- The code on the main branch, on the date shown on the app's page.
- One version of Python on one operating system, also shown there.
- Whether the main window opens within 45 seconds.

## What it doesn't cover

- **Every feature.** The script doesn't click through the app. Each page lists the features known to need packages.
- **Security.** This is not a code review. Nobody here has read the code of other people's apps. Read it yourself, or ask
  someone who can, before you trust an app with your files or passwords.
- **Other systems.** An app checked on Linux may behave differently on Windows or macOS.

## What gets listed

- The app has a tkinter window.
- It does its main job with only the standard library. Extra packages may add to it.
- It has a license.
- It isn't a hacking tool, a cheat, a bulk sender or a way round network rules.

The [script and its results](https://github.com/matthewdeanmartin/awesome-stdlib-apps) are public.

## Where the apps come from

A script searches GitHub, GitLab, PyPI and other places for tkinter projects, reads their imports, and opens the ones that need no packages. Each
screenshot is then looked at, apps that don't belong are removed, and a description is written for this site. The picks
are the ones that seem most useful on a computer where you can't install software.

Matthew Martin runs this site and wrote some of the apps. Those are labeled.

## Add or remove an app

[Open an issue](https://github.com/matthewdeanmartin/awesome-stdlib-apps/issues). If you wrote an app and don't want it
here, say so and it will be removed.

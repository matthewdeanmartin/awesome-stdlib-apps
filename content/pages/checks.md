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
- **Security.** This is not a code review. Read the code, or ask someone who can.
- **Other systems.** An app checked on Linux may behave differently on Windows or macOS.

## What gets listed

- The app has a tkinter window.
- It does its main job with only the standard library. Extra packages may add to it.
- It says how to run it from a clone.

The [script and its results](https://github.com/matthewdeanmartin/awesome-stdlib-apps) are public. So far, apart
from the two that come with Python, every app here is written by the person who keeps this list.

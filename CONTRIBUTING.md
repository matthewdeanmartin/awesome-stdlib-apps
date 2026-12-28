# Contributing

## Suggest an app

Open an issue with a link to its repository. An app fits if:

- it opens a tkinter window;
- it does its main job with only Python's standard library, though extra packages may add to it;
- it has a license;
- it says how to run it from a clone;
- it isn't an attack tool, a cheat or a way to send bulk email.

A tutorial exercise doesn't fit, unless people would really use it.

## Add an app

You need Docker, [uv](https://docs.astral.sh/uv/), Node.js and make. Run `make install` once.

1. Add the app to `community.toml`. Write the title and description yourself: say what a person does with it.
2. Run `make check-apps APPS="owner__name"`. For an app that isn't on GitHub, use `gitlab.com__owner__name`. It opens the app and saves the result and a screenshot in `data/`. Look at
   the screenshot before publishing it.
3. If the result is `opens`, the site makes a page for it.
4. Run `make readme`. README.md is generated, so don't edit it by hand.
5. Run `make check`, then look at the site with `make serve`.

The site owner's own apps are in `apps.toml`, and have hand-written pages in `content/apps`.

## How apps are checked

Other people's code never runs on your computer. `tools/check_apps.py` opens each app in a container with a virtual
screen, no network, no privileges, and a read-only copy of the app. A container shares the host's kernel, so it is not a
perfect barrier: skim the code first, and don't check anything that looks hostile.

`make check-apps-here` opens an app on your own computer, to test it on Windows or macOS. It refuses any app that isn't
marked `trusted = true` in `apps.toml`. Use that only for code you wrote or have read.

## Find apps

`make find-apps` searches GitHub, GitLab, Forgejo and Gitea sites, SourceForge, PyPI and the Software Heritage archive. It
reads each project's imports, and opens the clean ones in the container. `make find-apps IN="forges pypi"` searches only
those places, and `make find-apps AGAIN=1` repeats the check without searching again.

`data/looked_at.json` records every app that was looked at and couldn't be listed, and why. The finder passes over those until
their code changes. `EVERYTHING=1` looks at them again. Apps that "need Windows" crashed on something only Windows has; ones
that "may need Windows" use such a thing somewhere, but failed for another reason. Apps turned down by a person are in
`candidates.toml`. The searches
and the list of rejected apps are in `candidates.toml`. It writes `spec/candidates.md` and a page of
screenshots, `.cache/review/index.html`. It needs the `gh` command, signed in.

## Change the site

- **Content:** `content/`. Versions, licenses, dates and commands come from `data/results.json`, not from the text.
- **Look:** `theme/`, built with [Pelican](https://getpelican.com/) and the
  [U.S. Web Design System](https://designsystem.digital.gov/). Don't add the "official website" banner; it is only for
  government sites.
- **Problems found in apps:** `spec/`.
- **Workflows:** after changing one, run `make gha-lock` and then `make gha-check`.

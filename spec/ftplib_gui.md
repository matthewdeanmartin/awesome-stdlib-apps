# ftplib_gui

Opens with no packages.

## `python-ftp-server` is a user-facing extra

Only the integration tests use it, but it is an extra and part of `all`, so users install it for nothing.

**Fix:** move it to a development group, and remove it from the README's table.

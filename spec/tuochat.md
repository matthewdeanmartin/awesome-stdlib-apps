# tuochat

Opens with no packages, once it has a config. Checked at `89a707d`.

## 1. A missing `conversations` folder can crash the GUI

`conversation_archive_dir(..., create=False)` in `tuochat/persistence/archive.py:160` sees that the folder is missing and
calls `allocate_archive_dir()`, which lists that same folder:

```text
FileNotFoundError: [WinError 3] The system cannot find the path specified: '...\tuochat\conversations'
```

Calling the function directly fails every time. The GUI calls it from `current_writing_directory()`
(`tuochat/gui/app.py:1264`). It stopped the GUI from opening in one run; later launches were fine, so timing
or earlier state matters.

**Fix:** in `allocate_archive_dir()`, treat a missing `root` as empty. Test it with `create=False` and no folder.

## 2. First run of `gui` asks questions in the terminal

`python -m tuochat gui` with no config starts the terminal setup wizard, so no window appears. If input is closed,
"Please enter 1 or 2." repeats forever (`tuochat/cli/commands/auth_cmd.py:158`).

**Fix:** stop on end of input.

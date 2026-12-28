"""Open one app's real window, record what happened, then close it.

Runs on a Python with no packages, started by check_apps.py with the app's clone
as the working directory: drive.py MODULE_OR_SCRIPT [ARGS...]. Prints one
"@@{json}" line. In the container it also sends back a picture of the screen.
"""

import base64
import json
import os
import platform
import runpy
import subprocess
import sys
import tkinter
import tkinter.messagebox
import traceback

OPEN_MILLISECONDS = 3000
OTHER_LOOP_MILLISECONDS = 8000  # for apps that wait in their own loop or a dialog, and never call mainloop

result = {"opened": False, "title": "", "widgets": 0, "missing": [], "errors": [], "dialogs": []}
result["python"] = platform.python_version()
result["platform"] = f"{platform.system()} {platform.release()}" if os.name == "nt" else platform.system()


class MissingImportLog:
    """Last finder on sys.meta_path, so it only sees imports nothing else found."""

    @staticmethod
    def find_spec(name, path=None, target=None):
        if path is None and "." not in name and name not in sys.stdlib_module_names and name not in result["missing"]:
            result["missing"].append(name)
        return None


def finish():
    print("@@" + json.dumps(result), flush=True)
    os._exit(0)  # apps leave threads running


def screenshot():
    if "DRIVE_SCREENSHOT" not in os.environ:
        return
    command = ["import", "-window", "root", "-trim", "+repage", "-colors", "255", "png8:-"]
    picture = subprocess.run(command, capture_output=True, timeout=20, check=False).stdout
    result["screenshot"] = base64.b64encode(picture).decode("ascii")


def count_widgets(widget):
    return 1 + sum(count_widgets(child) for child in widget.winfo_children())


def fake_dialog(kind):
    def show(title=None, message=None, **_options):
        result["dialogs"].append(f"{kind}: {title}: {message}"[:300])
        return False

    return show


def patch_tkinter():
    real_mainloop = tkinter.Misc.mainloop
    real_init = tkinter.Tk.__init__

    def record(root):
        result.update(opened=True, title=root.title(), widgets=count_widgets(root))
        screenshot()
        finish()

    def mainloop(self, n=0):
        root = self._root()
        root.after(OPEN_MILLISECONDS, record, root)
        real_mainloop(self, n)

    def init(self, *args, **options):
        real_init(self, *args, **options)
        self.after(OTHER_LOOP_MILLISECONDS, record, self)

    def report_callback_exception(_self, kind, value, _trace):
        result["errors"].append(f"{kind.__name__}: {value}"[:300])

    tkinter.Misc.mainloop = mainloop
    tkinter.mainloop = lambda n=0: mainloop(tkinter._get_default_root("run the main loop"), n)
    tkinter.Tk.__init__ = init
    tkinter.Tk.report_callback_exception = report_callback_exception
    # A modal dialog would block the run forever.
    for name in dir(tkinter.messagebox):
        if name.startswith(("show", "ask")):
            setattr(tkinter.messagebox, name, fake_dialog(name))


def main():
    target = sys.argv[1]
    sys.argv = sys.argv[1:]
    is_script = target.lower().endswith((".py", ".pyw"))
    # What "python app.py" and "python -m app" do.
    sys.path[0] = os.path.dirname(os.path.abspath(target)) if is_script else os.getcwd()
    sys.meta_path.append(MissingImportLog)
    patch_tkinter()
    try:
        if is_script:
            runpy.run_path(os.path.abspath(target), run_name="__main__")  # python makes __file__ absolute too
        else:
            runpy.run_module(target, run_name="__main__", alter_sys=True)
    except SystemExit as error:
        result["errors"].append(f"exited before opening a window: {error.code}")
    except BaseException as error:
        result["errors"].append(f"{type(error).__name__}: {error}"[:300])
        traceback.print_exc()
    finish()


if __name__ == "__main__":
    main()

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import check_apps
import find_candidates
import forges


def block(*lines):
    return "```bash\n" + "\n".join(lines) + "\n```\n"


class ReadmeTests(unittest.TestCase):
    def from_clone(self, text):
        return check_apps.check_readme(text, [])["from_clone"]

    def test_clone_and_run(self):
        self.assertEqual(self.from_clone(block("git clone x", "cd x", "python -m x")), "yes")

    def test_missing_cd(self):
        self.assertEqual(self.from_clone(block("git clone x", "python -m x")), "no cd step")

    def test_sync_needs_pypi(self):
        self.assertEqual(self.from_clone(block("git clone x", "cd x", "uv sync")), "needs PyPI")

    def test_no_clone(self):
        self.assertEqual(self.from_clone(block("pipx install x")), "none")

    def test_undocumented_extras(self):
        found = check_apps.check_readme('pip install "x[trash]" or `xml`', ["trash", "xml", "all"])
        self.assertEqual(found["extras_undocumented"], ["all"])


class ImportTests(unittest.TestCase):
    def test_only_unguarded_third_party(self):
        with tempfile.TemporaryDirectory() as name:
            package = Path(name) / "app"
            package.mkdir()
            (package / "main.py").write_text(
                "import os, rich\nimport app.other\ntry:\n    import black\nexcept ImportError:\n    black = None\n"
                "def f():\n    import glom\n",
                encoding="utf-8",
            )
            self.assertEqual(check_apps.unguarded_imports(Path(name), "app"), {"rich": "app/main.py:1"})


class SourceTests(unittest.TestCase):
    def read(self, **files):
        with tempfile.TemporaryDirectory() as name:
            for path, text in files.items():
                target = Path(name) / path.replace("__in__", "/")
                target.parent.mkdir(exist_ok=True)
                target.with_suffix(".py").write_text(text, encoding="utf-8")
            return find_candidates.read_source(Path(name))

    def test_finds_script_and_ignores_test_imports(self):
        window = "import tkinter\nimport helper\nif __name__ == '__main__':\n    tkinter.Tk().mainloop()\n"
        found = self.read(main=window, helper="x = 1\n", tests__in__case="import pytest\n")
        self.assertEqual(found["third_party"], [])
        self.assertEqual(found["starts"], [{"script": "main.py"}])

    def test_finds_package_in_src(self):
        with tempfile.TemporaryDirectory() as name:
            package = Path(name) / "src" / "app"
            package.mkdir(parents=True)
            (package / "__init__.py").touch()
            (package / "__main__.py").write_text("import tkinter\n", encoding="utf-8")
            self.assertEqual(find_candidates.read_source(Path(name))["starts"], [{"module": "app", "folder": "src"}])

    def test_reports_third_party(self):
        self.assertEqual(self.read(main="import tkinter\nimport customtkinter\n")["third_party"], ["customtkinter"])


class ForgeTests(unittest.TestCase):
    def test_names(self):
        self.assertEqual(check_apps.repo_name("a/b.c"), "a__b.c")
        self.assertEqual(check_apps.repo_name("https://gitlab.com/a/sub/b"), "gitlab.com__a__sub__b")

    def test_addresses(self):
        self.assertEqual(forges.split_address("https://www.gitlab.com/a/b/-/tree/main"), ("gitlab.com", "a/b"))
        self.assertEqual(forges.split_address("https://codeberg.org/a/b.git"), ("codeberg.org", "a/b"))
        for bad in ("ext::sh -c x", "git@github.com:a/b.git", "https://example.com/", "https://gitlab.com/a/--b c"):
            self.assertEqual(forges.split_address(bad), ("", ""), bad)

    def test_license_from_clone(self):
        with tempfile.TemporaryDirectory() as name:
            self.assertEqual(find_candidates.find_license(Path(name)), "")
            (Path(name) / "COPYING").write_text("GNU GENERAL PUBLIC LICENSE\n   Version 3, 29 June 2007", encoding="utf-8")
            self.assertEqual(find_candidates.find_license(Path(name)), "GPL-3.0")


class WindowsTests(unittest.TestCase):
    def test_how_sure(self):
        with tempfile.TemporaryDirectory() as name:
            main = Path(name) / "main.py"
            main.write_text("import tkinter\n", encoding="utf-8")
            self.assertEqual(find_candidates.failure("module 'ctypes' has no attribute 'windll'", Path(name)), "needs Windows")
            self.assertEqual(find_candidates.failure("exit code 1", Path(name)), "did not open")
            main.write_text("import tkinter\nimport winreg\n", encoding="utf-8")
            self.assertEqual(find_candidates.failure("exit code 1", Path(name)), "may need Windows")
            self.assertEqual(find_candidates.windows_call(Path(name)), "main.py:2")


class ScreenshotTests(unittest.TestCase):
    def test_only_keeps_png(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "shot.png"
            check_apps.save_screenshot({"screenshot": "bm90IGEgcGljdHVyZQ=="}, path)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()

"""Copy the screenshots, and the USWDS scripts, fonts and icons the site uses, into the theme."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "node_modules" / "@uswds" / "uswds" / "dist"
TARGET = ROOT / "theme" / "static" / "uswds"

shutil.rmtree(TARGET, ignore_errors=True)
for pattern in ("js/uswds.min.js", "js/uswds-init.min.js", "fonts/public-sans/*.woff2", "fonts/roboto-mono/*.woff2",
                "img/usa-icons/*.svg", "img/*.svg"):
    for path in SOURCE.glob(pattern):
        copy = TARGET / path.relative_to(SOURCE)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, copy)

SCREENSHOTS = ROOT / "theme" / "static" / "screenshots"
shutil.rmtree(SCREENSHOTS, ignore_errors=True)
shutil.copytree(ROOT / "data" / "screenshots", SCREENSHOTS)

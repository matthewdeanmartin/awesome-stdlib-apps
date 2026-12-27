"""Settings for the published site."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pelicanconf import *  # noqa: E402, F403

SITEURL = "https://matthewdeanmartin.github.io/awesome-stdlib-apps"

"""Builds every SVG in assets/ and README.md from profile.json.

    python3 scripts/build.py            # from the saved data/github.json (no token needed)
    GH_TOKEN=... python3 scripts/build.py --fetch   # refresh GitHub data first (the Action)
"""

from __future__ import annotations

import os
import sys

from kit import ASSETS, CONFIG, write
from terminal import hero
from charts import render_charts


def main() -> None:
    import companion
    import live
    from projects import projects
    from readme import readme
    from sections import sections

    if "--fetch" in sys.argv:
        data = live.fetch(CONFIG["login"], os.environ["GH_TOKEN"])
        live.save(data)
    else:
        data = live.load()

    for old in ASSETS.glob("project-*.svg"):
        old.unlink()
    hero()
    sections()
    graphs = render_charts(data)
    write("now.svg", live.now_card(data))
    repos = projects(data)
    readme(repos, graphs)
    companion.apply()  # last: she is drawn on top of the finished pictures


if __name__ == "__main__":
    main()

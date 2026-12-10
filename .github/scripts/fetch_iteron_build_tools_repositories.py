#!/usr/bin/env python3
"""Fetch components required by OnlyOffice build_tools without running make."""
from __future__ import annotations

from pathlib import Path
import os
import sys

ROOT = Path.cwd().resolve()


def main() -> int:
    scripts = ROOT / "scripts"
    sys.path.insert(0, str(scripts))
    sys.path.insert(0, str(scripts / "develop"))
    sys.path.insert(0, str(scripts / "develop" / "vendor"))
    sys.path.insert(0, str(scripts / "core_common"))
    sys.path.insert(0, str(scripts / "core_common" / "modules"))
    sys.path.insert(0, str(scripts / "core_common" / "modules" / "android"))

    import base
    import config

    os.chdir(ROOT)
    config.parse()
    repositories = base.get_repositories()
    base.update_repositories(repositories)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

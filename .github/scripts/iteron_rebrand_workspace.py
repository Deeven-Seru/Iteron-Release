#!/usr/bin/env python3
"""Run Iteron rebranding on OnlyOffice DesktopEditors + build_tools workspace repos."""
from __future__ import annotations

from pathlib import Path
import os
import subprocess
import sys

REPO_NAMES = [
    "DesktopEditors",
    "desktop-apps",
    "desktop-sdk",
    "core",
    "sdkjs",
    "web-apps",
    "dictionaries",
    "document-templates",
    "oforms.onlyoffice.com",
    "onlyoffice.github.io",
    "core-fonts",
    "document-formats",
    "document-server-integration",
    "sdkjs-forms",
    "sdkjs-native",
    "sdkjs-ooxml",
    "web-apps-mobile",
]

# Apply icon/reskin hooks after source rebranding.
SCRIPT_DIR = Path(__file__).resolve().parent


def run(script: Path, target: Path) -> None:
    if not target.is_dir():
        return
    env = os.environ.copy()
    print(f"Iteron rebranding: {target}")
    subprocess.run([sys.executable, str(script), str(target)], check=True, env=env)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: iteron_rebrand_workspace.py WORKSPACE_ROOT", file=sys.stderr)
        return 2
    workspace = Path(sys.argv[1]).resolve()
    rebrand_script = SCRIPT_DIR / "iteron_rebrand.py"
    icons_script = SCRIPT_DIR / "iteron_icons.py"
    reskin_script = SCRIPT_DIR / "apply_iteron_reskin.py"

    for name in REPO_NAMES:
        target = workspace / name
        if not target.is_dir():
            continue
        run(rebrand_script, target)

    # Known artwork inside desktop-apps; generated source asset committed in
    # DesktopEditors is not required for CI if PIL can create the fallback.
    run(icons_script, workspace / "desktop-apps")
    run(reskin_script, workspace / "web-apps")

    # `iteron_icons.py` can also find assets under a full DesktopEditors root.
    run(icons_script, workspace / "DesktopEditors")
    run(icons_script, workspace / "web-apps")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

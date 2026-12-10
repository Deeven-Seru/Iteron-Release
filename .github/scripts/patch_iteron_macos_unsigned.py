#!/usr/bin/env python3
"""Patch rebranded OnlyOffice Fastfile to permit unsigned Iteron macOS releases."""
from __future__ import annotations

from pathlib import Path
import sys

OLD_NOTARIZE = """    notarize(
      package: app,
      print_log: true,
      # verbose: true
    )"""
NEW_NOTARIZE = """    if ENV["ITERON_UNSIGNED"] != "1"
      notarize(
        package: app,
        print_log: true,
        # verbose: true
      )
    end"""

OLD_XCARGS_GCC = '    xcargs += " GCC_PREPROCESSOR_DEFINITIONS=\'#{preprocessor_defs.join(\' \')}\'"'
ALT_XCARGS_GCC = "    xcargs += \" GCC_PREPROCESSOR_DEFINITIONS='#{preprocessor_defs.join(' ')}'\""

UNSIGNED_XCARGS = """
    if ENV["ITERON_UNSIGNED"] == "1"
      xcargs += " CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY=''"
    end

"""


def patch_fastfile(path: Path) -> None:
    if not path.exists():
        print(f"Fastfile not found: {path}")
        return
    text = path.read_text(encoding="utf-8", errors="replace")

    if OLD_NOTARIZE in text:
        text = text.replace(OLD_NOTARIZE, NEW_NOTARIZE)
    elif "if ENV[\"ITERON_UNSIGNED\"] != \"1\"" not in text:
        print("WARNING: notarize block not found")

    text = text.replace(
        "codesigning_identity: ENV[\"CODESIGNING_IDENTITY\"],",
        "codesigning_identity: ENV[\"ITERON_UNSIGNED\"] == \"1\" ? nil : ENV[\"CODESIGNING_IDENTITY\"],",
    )
    text = text.replace(
        "export_method: 'developer-id',",
        "export_method: ENV[\"ITERON_UNSIGNED\"] == \"1\" ? 'mac-application' : 'developer-id',",
    )

    if UNSIGNED_XCARGS.strip() not in text:
        if ALT_XCARGS_GCC in text:
            text = text.replace(ALT_XCARGS_GCC, UNSIGNED_XCARGS + ALT_XCARGS_GCC)
        elif OLD_XCARGS_GCC in text:
            text = text.replace(OLD_XCARGS_GCC, UNSIGNED_XCARGS + OLD_XCARGS_GCC)
        else:
            print("WARNING: GCC preprocessor xcargs line not found")

    path.write_text(text, encoding="utf-8")


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    patch_fastfile(root / "desktop-apps" / "macos" / "fastlane" / "Fastfile")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

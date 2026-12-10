#!/usr/bin/env python3
"""Set Android Gradle wrapper to a version supported by current Android Gradle Plugin."""
from __future__ import annotations

from pathlib import Path
import re
import sys

GRADLE_VERSION = "8.13"
GRADLE_SHA256 = "20f1b1176237254a6fc204d8434196fa11a4cfb387567519c61556e8710aed78"


def patch_wrapper(root: Path) -> None:
    # Older without-editors Android trees omit :libshared from settings even
    # though appmanager depends on it. Link the sibling app_manager module.
    settings = root / "app_manager_from_libs" / "settings.gradle.kts"
    if settings.exists():
        settings_text = settings.read_text(encoding="utf-8", errors="replace")
        if 'project(":libshared")' not in settings_text:
            settings_text += (
                "\ninclude(\":libshared\")\n"
                "project(\":libshared\").projectDir = File(settingsDir, \"../app_manager/libshared\")\n"
            )
            settings.write_text(settings_text, encoding="utf-8")

    wrapper = root / "app_manager_from_libs" / "gradle" / "wrapper" / "gradle-wrapper.properties"
    if not wrapper.exists():
        print(f"Gradle wrapper not found: {wrapper}")
        return
    text = wrapper.read_text(encoding="utf-8", errors="replace")
    text = re.sub(
        r"distributionUrl=.*",
        lambda _: f"distributionUrl=https\\://services.gradle.org/distributions/gradle-{GRADLE_VERSION}-bin.zip",
        text,
    )
    if re.search(r"^distributionSha256Sum=", text, flags=re.MULTILINE):
        text = re.sub(
            r"^distributionSha256Sum=.*$",
            f"distributionSha256Sum={GRADLE_SHA256}",
            text,
            flags=re.MULTILINE,
        )
    else:
        text += f"\ndistributionSha256Sum={GRADLE_SHA256}\n"
    wrapper.write_text(text, encoding="utf-8")


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    patch_wrapper(root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

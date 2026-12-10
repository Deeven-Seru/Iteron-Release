#!/usr/bin/env python3
"""Replace known OnlyOffice Android launcher artwork with Iteron artwork."""
from __future__ import annotations

from pathlib import Path
import sys

ADAPTIVE_FOREGROUND_108 = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
  <!-- Iteron letter-I mark; no OnlyOffice artwork. -->
  <path android:pathData="M39,30H69V38H39Z" android:fillColor="#30E7C0" />
  <path android:pathData="M39,70H69V78H39Z" android:fillColor="#30E7C0" />
  <path android:pathData="M46,30H58V78H46Z" android:fillColor="#30E7C0" />
</vector>
"""

VECTOR_48 = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp"
    android:height="48dp"
    android:viewportWidth="48"
    android:viewportHeight="48">
  <path android:pathData="M17,13H31V17H17Z" android:fillColor="#30E7C0" />
  <path android:pathData="M17,31H31V35H17Z" android:fillColor="#30E7C0" />
  <path android:pathData="M22,13H26V35H22Z" android:fillColor="#30E7C0" />
</vector>
"""

MONOCHROME_108 = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
  <path android:pathData="M39,30H69V38H39Z" android:fillColor="#FFFFFF" />
  <path android:pathData="M39,70H69V78H39Z" android:fillColor="#FFFFFF" />
  <path android:pathData="M46,30H58V78H46Z" android:fillColor="#FFFFFF" />
</vector>
"""


def replace_android_icons(root: Path) -> list[str]:
    changed: list[str] = []
    res_roots = list(root.glob("app_manager/appmanager/src/main/res")) + list(root.glob("appmanager/src/main/res"))
    if (root / "src" / "main" / "res").exists():
        res_roots.append(root / "src" / "main" / "res")

    for res in res_roots:
        targets = [
            (res / "drawable" / "ic_launcher_foreground.xml", ADAPTIVE_FOREGROUND_108),
            (res / "drawable" / "ic_launcher_round.xml", VECTOR_48),
            (res / "drawable" / "ic_launcher_monochrome.xml", MONOCHROME_108),
        ]
        for target, content in targets:
            if target.parent.exists():
                target.write_text(content, encoding="utf-8")
                changed.append(target.relative_to(root).as_posix())

        background = res / "values" / "ic_launcher_background.xml"
        if background.exists():
            background.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<resources>\n'
                '    <color name="ic_launcher_background">#09111C</color>\n'
                '</resources>\n',
                encoding="utf-8",
            )
            changed.append(background.relative_to(root).as_posix())

    return sorted(set(changed))


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    changed = replace_android_icons(root)
    print(f"Replaced {len(changed)} Android launcher artwork files.")
    for path in changed:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

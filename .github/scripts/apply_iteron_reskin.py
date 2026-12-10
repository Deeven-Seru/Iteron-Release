#!/usr/bin/env python3
"""Inject an additive Iteron reskin into ONLYOFFICE web-apps LESS themes."""
from __future__ import annotations

from pathlib import Path
import sys

RESKIN_LESS = """// Iteron additive reskin. Original legal notices are intentionally untouched.
// Accent-forward dark-navy/teal treatment; document content remains unchanged.
.theme-white,
.theme-dark,
.theme-type-dark,
.theme-gray,
.theme-night,
.theme-dark-contrast,
.theme-classic {
    // Primary accent controls
    --background-primary-dialog-button: #0f9f86;
    --background-accent-button: #0f9f86;
    --highlight-primary-dialog-button-hover: #0bc4a6;
    --highlight-primary-dialog-button-pressed: #087c69;
    --highlight-text-select: #0f9f86;
    --border-preview-hover: #5b8cff;
    --border-preview-select: #0f9f86;
    --border-control-focus: #0f9f86;
    --border-button-pressed-focus: #0bc4a6;
    --text-link: #077f6b;
    --text-link-hover: #056a59;
    --text-link-active: #056a59;
    --text-link-visited: #077f6b;
    --icon-blue-primary: #0f9f86;
    --icon-blue-secondary: #d0ffdf;
    --icon-success: #0f9f86;

    // Application chrome accents for all document types
    --highlight-header-tab-underline-document: #2ee2bf;
    --highlight-header-tab-underline-spreadsheet: #2ee2bf;
    --highlight-header-tab-underline-presentation: #2ee2bf;
    --highlight-header-tab-underline-pdf: #2ee2bf;
    --highlight-header-tab-underline-visio: #2ee2bf;
    --highlight-toolbar-tab-underline-document: #2ee2bf;
    --highlight-toolbar-tab-underline-spreadsheet: #2ee2bf;
    --highlight-toolbar-tab-underline-presentation: #2ee2bf;
    --highlight-toolbar-tab-underline-pdf: #2ee2bf;
    --highlight-toolbar-tab-underline-visio: #2ee2bf;
}
"""


def find_less_dir(root: Path) -> Path | None:
    candidates = [
        root / "web-apps" / "apps" / "common" / "main" / "resources" / "less",
        root / "apps" / "common" / "main" / "resources" / "less",
        root / "common" / "main" / "resources" / "less",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return None


def apply_reskin(root: Path) -> list[str]:
    less_dir = find_less_dir(root)
    if less_dir is None:
        print("web-apps LESS directory not found; no in-app reskin injected")
        return []

    changed: list[str] = []
    reskin_path = less_dir / "iteron-reskin.less"
    reskin_path.write_text(RESKIN_LESS, encoding="utf-8")
    changed.append(reskin_path.relative_to(root).as_posix())

    import_line = '@import "iteron-reskin.less";\n'
    # Append after theme definitions so equal-specificity selectors in the
    # generated Iteron stylesheet win in source order for every theme.
    for name in [
        "colors-table-white.less",
        "colors-table-dark.less",
        "colors-table-dark-contrast.less",
        "colors-table-gray.less",
        "colors-table-night.less",
        "colors-table-classic.less",
    ]:
        path = less_dir / name
        if not path.exists():
            continue
        current = path.read_text(encoding="utf-8-sig", errors="replace")
        if import_line.strip() in current:
            continue
        suffix = "" if current.endswith("\n") or current == "" else "\n"
        path.write_text(current + suffix + "\n" + import_line, encoding="utf-8")
        changed.append(path.relative_to(root).as_posix())

    return changed


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    changed = apply_reskin(root)
    print(f"Applied Iteron reskin to {len(changed)} files")
    for path in changed:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

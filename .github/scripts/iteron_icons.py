#!/usr/bin/env python3
"""Replace known OnlyOffice application/logo artwork with generated Iteron artwork."""
from __future__ import annotations

from pathlib import Path
import os
import sys

from PIL import Image

PRODUCT = "Iteron"

SIMPLE_ITERON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
  <rect x="64" y="64" width="896" height="896" rx="192" fill="#09111c"/>
  <rect x="64" y="64" width="896" height="896" rx="192" fill="none" stroke="#2ee2bf" stroke-width="10"/>
  <rect x="250" y="230" width="524" height="530" rx="56" fill="#122636" stroke="#477084" stroke-width="6"/>
  <rect x="430" y="300" width="164" height="424" rx="42" fill="#30e7c0"/>
  <rect x="392" y="300" width="240" height="86" rx="42" fill="#30e7c0"/>
  <rect x="392" y="638" width="240" height="86" rx="42" fill="#30e7c0"/>
  <rect x="304" y="338" width="56" height="56" rx="14" fill="#5b8cff"/>
  <rect x="664" y="338" width="56" height="56" rx="14" fill="#ffbe5c"/>
  <rect x="304" y="626" width="56" height="56" rx="14" fill="#ffbe5c"/>
  <rect x="664" y="626" width="56" height="56" rx="14" fill="#5b8cff"/>
</svg>
"""


def source_image(root: Path) -> Image.Image:
    candidates = [
        Path(os.environ["ITERON_ICON_SOURCE"]) if os.environ.get("ITERON_ICON_SOURCE") else root / "assets" / "iteron" / "iteron-icon-1024.png",
        root / "assets" / "iteron" / "iteron-icon-1024.png",
        root.parent / "DesktopEditors" / "assets" / "iteron" / "iteron-icon-1024.png",
        root.parent / "iteron-icon-source.png",
        Path("/tmp/opencode/iteron-icons/iteron-icon-1024.png"),
        Path("/home/deeven/iteron-release/iteron-icon-source.png"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return Image.open(candidate).convert("RGBA").resize((1024, 1024))
    # Fallback: create a simple readable Iteron tile if the committed source is
    # absent. CI checks out the committed source in assets/iteron.
    img = Image.new("RGBA", (1024, 1024), (9, 17, 28, 255))
    return img


def save_png(img: Image.Image, target: Path, size: int) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    rendered = img.resize((size, size), Image.Resampling.LANCZOS)
    rendered.save(target)


def replace_ico(img: Image.Image, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    img.save(target, sizes=[(16,16), (24,24), (32,32), (48,48), (64,64), (128,128), (256,256)])


def replace_icns(img: Image.Image, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    img.save(target, format="ICNS")


def replace_known_artwork(root: Path) -> list[str]:
    img = source_image(root)
    changed: list[str] = []

    def note(path: Path) -> None:
        changed.append(path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path))

    # Windows and Linux app icons.
    for rel in [
        "win-linux/res/icons/desktopeditors.ico",
        "win-linux/extras/update-daemon/res/icons/desktopeditors.ico",
        "win-linux/extras/projicons/res/icons/desktopeditors.ico",
    ]:
        for base in [root, root / "desktop-apps"]:
            target = base / rel
            if target.parent.exists() or (base / rel.split("/", 1)[0]).exists():
                replace_ico(img, target)
                note(target)

    # Application logos used by start window, tabs, dock, splash, and shell.
    logo_search_roots = [root, root / "desktop-apps"]
    for search_root in logo_search_roots:
        icons_dir = search_root / "win-linux" / "res" / "icons"
        if not icons_dir.exists():
            icons_dir = search_root / "desktop-apps" / "win-linux" / "res" / "icons"
        if not icons_dir.exists():
            continue
        for rel in [
            "logo.svg", "logo_light.svg", "logo_dark.svg", "splash.svg",
            "app-icon_64.png", "dock.png", "dock@1.5x.png", "dock@2x.png",
            "logo.png", "logo_light.png", "logo_dark.png",
            "logo_light@1.25x.png", "logo_light@1.5x.png", "logo_light@1.75x.png", "logo_light@2x.png",
            "logo_dark@1.25x.png", "logo_dark@1.5x.png", "logo_dark@1.75x.png", "logo_dark@2x.png",
        ]:
            target = icons_dir / rel
            if not target.exists():
                continue
            if target.suffix.lower() == ".svg":
                target.write_text(SIMPLE_ITERON_SVG, encoding="utf-8")
            else:
                # Preserve existing dimensions for shell-specific sizes.
                try:
                    with Image.open(target) as original:
                        target_size = original.size
                except Exception:
                    target_size = (64, 64)
                rendered = img.resize(target_size, Image.Resampling.LANCZOS)
                rendered.save(target)
            note(target)

    # Locate app icon sets regardless of whether root is DesktopEditors or
    # desktop-apps. Rebrand generated artwork, not document-format icons.
    search_roots = [root, root / "desktop-apps"]
    for search_root in search_roots:
        if not search_root.exists():
            continue

        mac_appicon = search_root / "macos" / "ONLYOFFICE" / "Images.xcassets" / "AppIcon.appiconset"
        # Build_tools rebranding does not rename the Xcode project directory;
        # check Iteron too for already-rebranded checkouts.
        if not mac_appicon.exists():
            mac_appicon = search_root / "macos" / "Iteron" / "Images.xcassets" / "AppIcon.appiconset"
        if mac_appicon.exists():
            sizes = {
                "16x16.png": 16,
                "32x32.png": 32,       # 16x16 @2x
                "32x32-1.png": 32,     # 32x32 @1x
                "64x64.png": 64,       # 32x32 @2x
                "128x128.png": 128,
                "256x256.png": 256,    # 128x128 @2x
                "256x256-1.png": 256,  # 256x256 @1x
                "512x512.png": 512,    # 256x256 @2x
                "512x512-1.png": 512,  # 512x512 @1x
                "1024x1024.png": 1024, # 512x512 @2x
            }
            for filename, size in sizes.items():
                target = mac_appicon / filename
                save_png(img, target, size)
                note(target)

        # Login-page product logos, excluding third-party cloud providers.
        simple_svg_targets = [
            "common/loginpage/res/img/idx-logo.svg",
            "common/loginpage/addondialog/assets/img/logo.svg",
            "common/loginpage/res/img/ai-tools-logo.svg",
        ]
        loginpage = search_root / "common" / "loginpage" if (search_root / "common").exists() else search_root / "desktop-apps" / "common" / "loginpage"
        if loginpage.exists():
            for rel in simple_svg_targets:
                target = (search_root / "desktop-apps" / rel) if (search_root / "desktop-apps").exists() and not (search_root / rel).exists() else search_root / rel
                if target.parent.exists() or target.parent.parent.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(SIMPLE_ITERON_SVG, encoding="utf-8")
                    note(target)

        onlyoffice_provider = search_root / "common" / "loginpage" / "providers" / "onlyoffice" / "assets"
        if not onlyoffice_provider.exists():
            onlyoffice_provider = search_root / "desktop-apps" / "common" / "loginpage" / "providers" / "onlyoffice" / "assets"
        if onlyoffice_provider.exists():
            for target in onlyoffice_provider.glob("*.svg"):
                target.write_text(SIMPLE_ITERON_SVG, encoding="utf-8")
                note(target)

    # Browser/editor icons in web-apps. Only application favicons are changed;
    # document-format icons remain intact.
    if root.name == "web-apps":
        apps = root / "apps"
    elif (root / "web-apps").exists():
        apps = root / "web-apps" / "apps"
    else:
        apps = root / "apps"
    if apps.exists():
        for app_name in ["documenteditor", "spreadsheeteditor", "presentationeditor", "pdfeditor", "visioeditor"]:
            target = apps / app_name / "main" / "resources" / "img" / "favicon.ico"
            if target.parent.exists():
                replace_ico(img, target)
                note(target)

    return sorted(set(changed))


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    changed = replace_known_artwork(root)
    print(f"Replaced {len(changed)} known OnlyOffice artwork files with Iteron artwork.")
    for path in changed:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

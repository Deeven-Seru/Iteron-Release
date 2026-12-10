#!/usr/bin/env python3
"""Set Android Gradle wrapper to a version supported by current Android Gradle Plugin."""
from __future__ import annotations

from pathlib import Path
import json
import re
import shutil
import sys

GRADLE_VERSION = "8.13"
GRADLE_SHA256 = "20f1b1176237254a6fc204d8434196fa11a4cfb387567519c61556e8710aed78"


def ensure_dummy_google_services(root: Path) -> None:
    """Provide non-secret Firebase-shaped JSON for unsigned debug MVP builds.

    This does not enable Firebase. It only satisfies Gradle's file check; no
    original OnlyOffice Firebase credentials are decrypted or reused.
    """
    appmanager = root / "app_manager" / "appmanager"
    if not appmanager.is_dir():
        return
    target = appmanager / "google-services.json"
    if target.exists():
        return
    config = {
        "project_info": {
            "project_number": "123456789012",
            "project_id": "iteron-experimental",
            "storage_bucket": "iteron-experimental.appspot.com",
        },
        "client": [
            {
                "client_info": {
                    "mobilesdk_app_id": "1:123456789012:android:1234567890abcdef",
                    "android_client_info": {"package_name": "com.iteron.documents"},
                },
                "oauth_client": [],
                "api_key": [{"current_key": "dummy-iteron-experimental-key"}],
                "services": {"appinvite_service": {"other_platform_oauth_client": []}},
            }
        ],
        "configuration_version": "1.0",
    }
    target.write_text(json.dumps(config, indent=2), encoding="utf-8")


def ensure_dummy_auth_strings(root: Path) -> None:
    """Create non-secret auth strings needed by AndroidManifest resource links."""
    values_dir = root / "toolkit" / "libtoolkit" / "src" / "main" / "res" / "values"
    if not values_dir.is_dir():
        return
    target = values_dir / "auth_strings.xml"
    if target.exists():
        current = target.read_text(encoding="utf-8", errors="replace")
        additions = []
        if 'name="account_type"' not in current:
            additions.append('    <string name="account_type">Iteron</string>')
        if 'name="account_auth_type"' not in current:
            additions.append('    <string name="account_auth_type">Iteron</string>')
        if additions:
            insertion = "\n".join(additions)
            if "</resources>" in current:
                current = current.replace("</resources>", insertion + "\n</resources>")
            else:
                current += insertion
            target.write_text(current, encoding="utf-8")
        return
    target.write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- Non-secret placeholders for unsigned experimental builds; login disabled. -->
    <string name="facebook_id">123456789012</string>
    <string name="facebook_secret">dummy-iteron-experimental</string>
    <string name="facebook_host">authorize</string>
    <string name="facebook_id_sheme">fb123456789012</string>
    <string name="account_type">Iteron</string>
    <string name="account_auth_type">Iteron</string>
</resources>
""",
        encoding="utf-8",
    )


ITERON_VECTOR_XML = """<?xml version="1.0" encoding="utf-8"?>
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


def ensure_libsnapshot(root: Path) -> None:
    """Link OnlyOffice snapshot Kotlin module without enabling editor modules."""
    settings = root / "app_manager" / "settings.gradle.kts"
    if settings.exists():
        current = settings.read_text(encoding="utf-8", errors="replace")
        if 'project(":libsnapshot")' not in current:
            current += (
                "\ninclude(\":libsnapshot\")\n"
                "project(\":libsnapshot\").projectDir = File(settingsDir, \"../libsnapshot\")\n"
            )
            settings.write_text(current, encoding="utf-8")

    appmanager = root / "app_manager" / "appmanager" / "build.gradle.kts"
    if appmanager.exists():
        current = appmanager.read_text(encoding="utf-8", errors="replace")
        dependency = 'implementation(project(":libsnapshot"))'
        if dependency not in current:
            anchor = 'implementation(project(":libtoolkit"))'
            if anchor in current:
                current = current.replace(anchor, anchor + "\n    " + dependency)
            else:
                current += "\ndependencies {\n    " + dependency + "\n}\n"
            appmanager.write_text(current, encoding="utf-8")


def ensure_android_resources(root: Path) -> None:
    """Rename/replace known OnlyOffice resource names after source rebranding."""
    appmanager = root / "app_manager" / "appmanager"
    app_res = appmanager / "src" / "main" / "res"
    toolkit_res = root / "toolkit" / "libtoolkit" / "src" / "main" / "res"
    if not app_res.is_dir():
        return

    # Original OnlyOffice storage icon -> generated Iteron resource.
    drawable = app_res / "drawable"
    original_storage = drawable / "ic_storage_onlyoffice.xml"
    storage_target = drawable / "ic_storage_iteron.xml"
    if original_storage.exists() and original_storage != storage_target:
        original_storage.unlink()
    storage_target.write_text(ITERON_VECTOR_XML, encoding="utf-8")

    # Original logo -> lower-case Android resource name required by AAPT.
    logo_target = drawable / "iteron_logo.xml"
    for original_name in ["only_office_logo.xml", "onlyoffice_logo.xml", "OnlyOffice_logo.xml", "ONLYOFFICE_logo.xml"]:
        original = drawable / original_name
        if original.exists() and original != logo_target:
            original.unlink()
    logo_target.write_text(ITERON_VECTOR_XML, encoding="utf-8")

    # Launcher drawable references a text logo in original OnlyOffice resources.
    for original_name in ["image_onlyoffice_text.xml", "image_OnlyOffice_text.xml", "image_ONLYOFFICE_text.xml"]:
        original = toolkit_res / "drawable" / original_name
        if original.exists():
            original.unlink()
    for night_original_name in ["image_onlyoffice_text.xml", "image_OnlyOffice_text.xml", "image_ONLYOFFICE_text.xml"]:
        original = toolkit_res / "drawable-night" / night_original_name
        if original.exists():
            original.unlink()
    image_target = toolkit_res / "drawable" / "image_iteron_text.xml"
    image_target.parent.mkdir(parents=True, exist_ok=True)
    image_target.write_text(ITERON_VECTOR_XML, encoding="utf-8")
    night_target = toolkit_res / "drawable-night" / "image_iteron_text.xml"
    night_target.parent.mkdir(parents=True, exist_ok=True)
    night_target.write_text(ITERON_VECTOR_XML, encoding="utf-8")

    replacements = {
        "@drawable/Iteron_logo": "@drawable/iteron_logo",
        "@drawable/only_office_logo": "@drawable/iteron_logo",
        "@drawable/onlyoffice_logo": "@drawable/iteron_logo",
        "@drawable/image_onlyoffice_text": "@drawable/image_iteron_text",
        "@drawable/ic_storage_onlyoffice": "@drawable/ic_storage_iteron",
    }
    xml_roots = [app_res, toolkit_res]
    for xml_root in xml_roots:
        if not xml_root.exists():
            continue
        for xml_path in xml_root.rglob("*.xml"):
            current = xml_path.read_text(encoding="utf-8", errors="replace")
            updated = current
            for old, new in replacements.items():
                updated = updated.replace(old, new)
            if updated != current:
                xml_path.write_text(updated, encoding="utf-8")

    # Rename known OnlyOffice Kotlin source files; source/class references have
    # already been rebranded, but Kotlin retains source-file names in DEX.
    app_manager_root = root / "app_manager"
    for original_name, replacement_name in {
        "OnlyOfficeCloudFragment.kt": "IteronCloudFragment.kt",
        "OnlyOfficeCloudView.kt": "IteronCloudView.kt",
        "OnlyOfficeCloudPresenter.kt": "IteronCloudPresenter.kt",
    }.items():
        for original in app_manager_root.rglob(original_name):
            target = original.with_name(replacement_name)
            if target.exists():
                original.unlink()
            else:
                original.rename(target)

    # Replace original OnlyOffice-branded sample documents with clean generated
    # Iteron samples. If replacements are unavailable, at least remove OnlyOffice
    # from asset names; CI in this release repository supplies replacements.
    samples = appmanager / "src" / "main" / "assets" / "samples"
    sample_map = {
        "ONLYOFFICE Sample Document.docx": "Iteron Sample Document.docx",
        "ONLYOFFICE Sample Presentation.pptx": "Iteron Sample Presentation.pptx",
        "ONLYOFFICE Sample Spreadsheet.xlsx": "Iteron Sample Spreadsheet.xlsx",
        "ONLYOFFICE Sample PDF Form.pdf": "Iteron Sample PDF Form.pdf",
    }
    replacement_roots = [
        root.parent / "iteron-release-repo" / "assets" / "iteron" / "samples",
        root.parent / "iteron-clean" / "assets" / "iteron" / "samples",
    ]
    replacement_dir = next((path for path in replacement_roots if path.is_dir()), None)
    if samples.is_dir():
        for original_name, replacement_name in sample_map.items():
            original = samples / original_name
            target = samples / replacement_name
            replacement = replacement_dir / replacement_name if replacement_dir else None
            if replacement is not None and replacement.exists():
                if original.exists():
                    original.unlink()
                shutil.copyfile(replacement, target)
            elif original.exists() and not target.exists():
                original.rename(target)
            elif original.exists() and target.exists():
                original.unlink()


def patch_wrapper(root: Path) -> None:
    ensure_dummy_google_services(root)
    ensure_dummy_auth_strings(root)
    ensure_libsnapshot(root)
    ensure_android_resources(root)
    wrapper = root / "app_manager" / "gradle" / "wrapper" / "gradle-wrapper.properties"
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

#!/usr/bin/env python3
"""Set Android Gradle wrapper to a version supported by current Android Gradle Plugin."""
from __future__ import annotations

from pathlib import Path
import json
import re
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


def patch_wrapper(root: Path) -> None:
    ensure_dummy_google_services(root)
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

#!/usr/bin/env python3
"""Conservative source rebrand for an ONLYOFFICE fork named Iteron.

Rebrands product branding while preserving copyright, license, warranty,
trademark, attribution, and original-source notices required for an
AGPLv3/commercial-licensed derivative. It does not claim to erase legal
attribution.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import date
from pathlib import Path

PRODUCT = "Iteron"
PRODUCT_LOWER = "iteron"
PRODUCT_UPPER = "ITERON"
MODIFICATION_DATE = date.today().isoformat()
REPO_URL = os.environ.get("ITERON_REPO_URL", "https://github.com/Deeven-Seru/Iteron-Release")

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".cache", ".idea", ".vscode", ".gradle",
    "node_modules", "bower_components", "vendor", "third_party", "thirdparty",
    "build", "dist", "out", "target", "bin", "obj", "__pycache__",
    ".dart_tool", ".externalNativeBuild", ".cxx",
}

# Text formats in OnlyOffice source, packaging, resources, workflows, and docs.
TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".rst", ".adoc", ".html", ".htm", ".xhtml",
    ".css", ".scss", ".sass", ".less", ".js", ".mjs", ".cjs", ".jsx", ".ts",
    ".tsx", ".json", ".json5", ".xml", ".xaml", ".xsd", ".xsl", ".xslt",
    ".plist", ".pbxproj", ".pbxproj", ".storyboard", ".xib", ".nib", ".strings",
    ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".hxx", ".m", ".mm",
    ".cs", ".vb", ".fs", ".java", ".kt", ".kts", ".gradle", ".dart", ".swift",
    ".py", ".rb", ".pl", ".pm", ".php", ".lua", ".sh", ".bash", ".zsh", ".fish",
    ".bat", ".cmd", ".ps1", ".psm1", ".psd1", ".yml", ".yaml", ".toml", ".ini",
    ".cfg", ".conf", ".config", ".properties", ".rc", ".resx", ".resw", ".qml",
    ".ui", ".desktop", ".service", ".socket", ".timer", ".target", ".nuspec",
    ".wxs", ".wxi", ".iss", ".nsi", ".nsh", ".spec", ".pro", ".pri", ".qbs",
    ".cmake", ".mak", ".mk", ".make", ".dockerfile", ".env", ".gitmodules",
    ".gitignore", ".gitattributes", ".editorconfig", ".prettierrc", ".eslintrc",
}

# Lines carrying legal provenance are deliberately left intact. Rebranding
# product chrome must not erase notices required by AGPLv3, CC BY-SA, other
# component licenses, or the original project's trademark attribution policy.
PROTECTED_LINE_RE = re.compile(
    r"copyright|©|\(c\)\s*\d{4}|\bC\s*\d{4}|ascensio\s+system|"
    r"all rights reserved|retain(?:ed)?\s+(?:all\s+)?(?:copyright|legal)|"
    r"license|licence|warranty|without any warranty|no warranty|"
    r"trademark|service\s+mark|attribution|appropriate legal notices|"
    r"original(?:ly)?\s+(?:developed|created|written|published)|"
    r"original\s+developer|original\s+software|original\s+version|"
    r"based\s+on\s+(?:the\s+)?original|modified\s+version|modifications?\s+made|"
    r"free\s+software\s+foundation|creative\s+commons|spdx-license|"
    r"copyright-holder|copyright\s+holder|author(?:s)?\s*[:=]",
    re.IGNORECASE,
)

# Source attribution files are never rewritten. LICENSE itself contains the
# unmodified AGPLv3 text and must not be edited.
PROTECTED_FILE_RE = re.compile(
    r"^(?:LICENSE(?:\..*)?|LICENCE(?:\..*)?|COPYING(?:\..*)?|NOTICE(?:\..*)?|"
    r"COPYRIGHT(?:\..*)?|AUTHORS(?:\..*)?|CONTRIBUTORS(?:\..*)?|"
    r"THIRD[-_]?PARTY(?:[-_].*)?|THIRDPARTY(?:[-_].*)?|thirdparty\.md)$",
    re.IGNORECASE,
)

# Longer phrases first. Keep visible product naming Iteron, while preserving
# nominative references in PROTECTED_LINE_RE lines.
BRAND_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bONLYOFFICE\s+Desktop\s+Editors\b", re.IGNORECASE), PRODUCT),
    (re.compile(r"\bONLYOFFICE\s+Desktop\s+Editor\b", re.IGNORECASE), PRODUCT),
    (re.compile(r"\bDesktopEditors\b"), PRODUCT),
    (re.compile(r"\bDesktop Editors\b", re.IGNORECASE), PRODUCT),
    (re.compile(r"\bDesktopEditor\b"), PRODUCT),
    (re.compile(r"\bDesktop Editor\b", re.IGNORECASE), PRODUCT),
    (re.compile(r"\bONLYOFFICE\s+Document\s+Editor\b", re.IGNORECASE), PRODUCT + " Document"),
    (re.compile(r"\bONLYOFFICE\s+Spreadsheet\s+Editor\b", re.IGNORECASE), PRODUCT + " Spreadsheet"),
    (re.compile(r"\bONLYOFFICE\s+Presentation\s+Editor\b", re.IGNORECASE), PRODUCT + " Presentation"),
    (re.compile(r"\bONLYOFFICE\s+Form\s+Creator\b", re.IGNORECASE), PRODUCT + " Form Creator"),
    (re.compile(r"\bONLYOFFICE\s+PDF\s+Editor\b", re.IGNORECASE), PRODUCT + " PDF"),
    (re.compile(r"\bONLYOFFICE\s+Docs\b", re.IGNORECASE), PRODUCT + " Docs"),
    (re.compile(r"\bONLYOFFICE\s+DocSpace\b", re.IGNORECASE), PRODUCT + " Space"),
    (re.compile(r"\bONLYOFFICE\s+Community\s+Server\b", re.IGNORECASE), PRODUCT + " Community Server"),
    (re.compile(r"\bONLYOFFICE\s+Document\s+Server\b", re.IGNORECASE), PRODUCT + " Document Server"),
    (re.compile(r"\bOnly\s+Office\b", re.IGNORECASE), PRODUCT),
]

# Case-preserving identifier replacements. Apply before generic branding.
IDENTIFIER_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\basc\.onlyoffice\.ONLYOFFICE\b", re.IGNORECASE), "com.iteron"),
    (re.compile(r"\basc\.onlyoffice\b", re.IGNORECASE), "com.iteron"),
    (re.compile(r"\borg\.onlyoffice\b", re.IGNORECASE), "com.iteron"),
    (re.compile(r"\bcom\.onlyoffice\b", re.IGNORECASE), "com.iteron"),
    (re.compile(r"\bONLYOFFICE_"), PRODUCT_UPPER + "_"),
    (re.compile(r"\bONLYOFFICE-"), PRODUCT_UPPER + "-"),
    (re.compile(r"\bONLYOFFICE\."), PRODUCT + "."),
    (re.compile(r"\bonlyoffice_"), PRODUCT_LOWER + "_"),
    (re.compile(r"\bonlyoffice-"), PRODUCT_LOWER + "-"),
    (re.compile(r"\bonlyoffice\."), PRODUCT_LOWER + "."),
    (re.compile(r"\bOnlyOffice"), PRODUCT),
    (re.compile(r"\bOnlyoffice"), PRODUCT),
    (re.compile(r"\bONLYOFFICE\b"), PRODUCT),
    (re.compile(r"\bonlyoffice\b"), PRODUCT_LOWER),
    (re.compile(r"\bOnly Office\b", re.IGNORECASE), PRODUCT),
    (re.compile(r"\bONLY OFFICE\b", re.IGNORECASE), PRODUCT),
    (re.compile(r"\bONLYOFFICE\b", re.IGNORECASE), PRODUCT),
]

# Replace public endpoints/domains only on unprotected lines. Attribution and
# license lines are left intact. Unknown product links point at this release,
# not at an unowned iteron.com domain or at ONLYOFFICE's commercial site.
URL_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"https?://(?:www\.)?onlyoffice\.com/app-directory[^\s\"'<>)]*", re.I), REPO_URL),
    (re.compile(r"https?://(?:www\.)?onlyoffice\.com[^\s\"'<>)]*", re.I), REPO_URL),
    (re.compile(r"https?://(?:www\.)?onlyoffice\.com", re.I), REPO_URL),
    (re.compile(r"https?://api\.onlyoffice\.com[^\s\"'<>)]*", re.I), REPO_URL + "/wiki"),
    (re.compile(r"https?://helpcenter\.onlyoffice\.com[^\s\"'<>)]*", re.I), REPO_URL + "/wiki"),
    (re.compile(r"https?://community\.onlyoffice\.com[^\s\"'<>)]*", re.I), REPO_URL + "/discussions"),
    (re.compile(r"https?://forum\.onlyoffice\.com[^\s\"'<>)]*", re.I), REPO_URL + "/discussions"),
    (re.compile(r"https?://docspace\.onlyoffice\.com/s/gnC2xcxWjHhHmsM", re.I), REPO_URL + "/blob/main/LICENSE"),
    (re.compile(r"https?://docspace\.onlyoffice\.com[^\s\"'<>)]*", re.I), REPO_URL),
    # Do not rewrite source-code references. Original repository URLs are
    # accurate provenance, and component sources are not all hosted in one repo.
]

SOURCE_NAME_RE = re.compile(r"only[ _-]?office", re.IGNORECASE)
PRODUCT_RESIDUE_RE = re.compile(r"ONLYOFFICE|OnlyOffice|Onlyoffice|Only Office|ONLY OFFICE|onlyoffice|only office", re.IGNORECASE)

ATTRIBUTION = f"""# Iteron attribution and modifications

Iteron is an independently rebranded, modified version of **ONLYOFFICE Desktop Editors**,
originally developed by **Ascensio System SIA**. It is not the original software and
is not sponsored, endorsed, or approved by Ascensio System SIA or the ONLYOFFICE team.

- Original project: <https://github.com/ONLYOFFICE/DesktopEditors>
- Original project name and trademarks: ONLYOFFICE; **ONLYOFFICE is a trademark of Ascensio System SIA.**
- Original copyright, license, warranty, attribution, and third-party notices: retained.
- License: GNU Affero General Public License version 3 (AGPLv3); see [LICENSE](LICENSE).
- Modifications: product name, visible branding, icons/theme accents, packaging names,
  repository/update links, and source references rebranded as **Iteron**; original
  copyright and legal notices retained; no original warranty added.
- Modification date: {MODIFICATION_DATE}
- Corresponding source for distributed Iteron builds: {REPO_URL}
- Source-code availability: releases must include or offer the complete corresponding
  source, including build scripts and modifications, under AGPLv3. A public SaaS
  deployment must offer source to its users. Separate commercial-only components
  and mobile apps require verification of their actual licenses before release.

This rebrand does **not** remove OnlyOffice references that are required legal
attribution or accurate nominative references to the original source. Removing
all original footprints would conflict with AGPLv3 and ONLYOFFICE's stated
trademark/attribution requirements. Consult counsel and the applicable component
licenses before commercial release. Iteron's generated artwork contains no
OnlyOffice logo, but license notices are not artwork.
"""

RESKIN_CSS = """/* Iteron reskin: safe additive overrides for ONLYOFFICE-derived UI. */
:root {
  --iteron-navy: #09111c;
  --iteron-panel: #122636;
  --iteron-teal: #2ee2bf;
  --iteron-blue: #5b8cff;
  --iteron-amber: #ffbe5c;
  --iteron-text: #e8f3f5;
}

/* Avoid replacing original legal notices; only refresh common accent chrome. */
body.iteron, body.iteron * { scrollbar-color: var(--iteron-teal) var(--iteron-navy); }
body.iteron { background: var(--iteron-navy); color: var(--iteron-text); }
body.iteron a { accent-color: var(--iteron-teal); }
body.iteron button, body.iteron .btn, body.iteron .button {
  border-color: var(--iteron-teal);
}
body.iteron .app-header, body.iteron .toolbar, body.iteron .asc-toolbar {
  background-color: var(--iteron-panel);
}
"""


def is_probably_text(path: Path) -> bool:
    name = path.name
    if name in {".gitmodules", ".gitignore", ".gitattributes", ".editorconfig", "Dockerfile", "Makefile", "Gemfile", "Rakefile"}:
        return True
    if name.lower().startswith("license") or name.lower().startswith("copying"):
        return True
    if path.suffix.lower() in TEXT_EXTENSIONS:
        return True
    if path.suffix == "":
        try:
            with path.open("rb") as f:
                chunk = f.read(4096)
            return b"\0" not in chunk
        except OSError:
            return False
    return False


def replace_onlyoffice_match(match: re.Match[str]) -> str:
    original = match.group(0)
    start = match.start()
    end = match.end()
    previous_char = match.string[start - 1] if start > 0 else ""
    next_char = match.string[end] if end < len(match.string) else ""

    if original.islower():
        return PRODUCT_LOWER
    if original.isupper() and (previous_char in {"_", "-", "."} or next_char in {"_", "-", "."}):
        return PRODUCT_UPPER
    return PRODUCT


def rebrand_line(line: str) -> str:
    # Preserve original legal/source attribution verbatim on protected lines.
    if PROTECTED_LINE_RE.search(line):
        return line

    # Original upstream source URLs are provenance, not product chrome. Shield
    # them while replacing OnlyOffice branding elsewhere on the same line.
    source_urls = list(dict.fromkeys(re.findall(
        r"https?://github\.com/ONLYOFFICE(?:-[A-Za-z0-9_.-]+)?(?:/[A-Za-z0-9_.-]+)*|"
        r"https?://raw\.githubusercontent\.com/ONLYOFFICE(?:-[A-Za-z0-9_.-]+)?(?:/[A-Za-z0-9_.-]+)*",
        line,
        flags=re.IGNORECASE,
    )))
    shielded = line
    for index, url in enumerate(source_urls):
        shielded = shielded.replace(url, f"__ITERON_SOURCE_URL_{index}__")

    for pattern, replacement in BRAND_REPLACEMENTS:
        shielded = pattern.sub(replacement, shielded)
    for pattern, replacement in IDENTIFIER_REPLACEMENTS:
        shielded = pattern.sub(replacement, shielded)
    for pattern, replacement in URL_REPLACEMENTS:
        shielded = pattern.sub(replacement, shielded)

    # Generic remaining product-name footprints, including embedded identifier
    # components (_ONLYOFFICE, onOnlyofficeButton, ONLYOFFICE_DESKTOP), CJK
    # adjacency, and unusual casing. Original upstream GitHub URLs are shielded.
    shielded = re.sub(r"onlyoffice", replace_onlyoffice_match, shielded, flags=re.IGNORECASE)
    shielded = re.sub(r"only[ _-]office", PRODUCT, shielded, flags=re.IGNORECASE)

    for index, url in enumerate(source_urls):
        shielded = shielded.replace(f"__ITERON_SOURCE_URL_{index}__", url)
    return shielded



def rebrand_text(text: str) -> str:
    return "".join(rebrand_line(line) for line in text.splitlines(keepends=True))


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and d != ".git"]
        for filename in filenames:
            path = Path(dirpath) / filename
            if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
                continue
            yield path


def find_residue(root: Path) -> list[dict[str, object]]:
    residue: list[dict[str, object]] = []
    for path in iter_files(root):
        rel = path.relative_to(root).as_posix()
        if rel in {"ITERON_REBRAND_RESIDUE.json"}:
            continue
        # CI/rebranding tooling contains match patterns, not shipped product
        # branding. The residue report is about product/source footprints.
        if rel.startswith(".github/scripts/"):
            continue
        if rel == ".github/workflows/iteron-release.yml":
            continue
        # Filenames are reported separately; this scan is content-focused.
        if PRODUCT_RESIDUE_RE.search(path.name):
            residue.append({"path": rel, "kind": "filename", "line": 0, "text": path.name})
        if not is_probably_text(path):
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (UnicodeDecodeError, OSError):
            try:
                text = path.read_text(encoding="cp1252")
            except (UnicodeDecodeError, OSError):
                continue
        for number, line in enumerate(text.splitlines(), 1):
            if PRODUCT_RESIDUE_RE.search(line):
                residue.append({
                    "path": rel,
                    "kind": "content",
                    "line": number,
                    "protected": bool(PROTECTED_LINE_RE.search(line)) or PROTECTED_FILE_RE.match(path.name) is not None,
                    "text": line[:500],
                })
    return residue


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: iteron_rebrand.py REPOSITORY_ROOT", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    changed_files = 0
    for path in iter_files(root):
        rel = path.relative_to(root)
        rel_posix = rel.as_posix()
        # Never rewrite legal notices, original license files, or Git metadata.
        if PROTECTED_FILE_RE.match(path.name):
            continue
        # This rebranding tool contains OnlyOffice match patterns and upstream
        # source URLs. Rebranding its own source would destroy the tool. The
        # generated attribution and report are already Iteron-oriented.
        if rel_posix.startswith(".github/scripts/"):
            continue
        if rel_posix in {"ITERON_ATTRIBUTION.md", "ITERON_REBRAND_RESIDUE.json", ".github/workflows/iteron-release.yml"}:
            continue
        # Upstream submodule sources are rebranded after checkout. Rewriting
        # .gitmodules here would break submodule checkout or silently repoint
        # sources to repositories that do not exist. Legal/source attribution
        # may retain upstream URLs.
        if rel.name == ".gitmodules":
            continue
        if not is_probably_text(path):
            continue
        try:
            raw = path.read_bytes()
            has_bom = raw.startswith(b"\xef\xbb\xbf")
            text = raw.decode("utf-8-sig" if has_bom else "utf-8")
            encoding = "utf-8"
        except UnicodeDecodeError:
            try:
                raw = path.read_bytes()
                has_bom = False
                text = raw.decode("cp1252")
                encoding = "cp1252"
            except (UnicodeDecodeError, OSError):
                continue
        except OSError:
            continue

        rebranded = rebrand_text(text)
        if rebranded == text:
            continue
        newline = "\r\n" if "\r\n" in text and "\n" in text else "\n"
        # splitlines(keepends=True) preserves existing per-line endings; don't
        # normalize them. Re-encode with the original BOM when present.
        payload = rebranded.encode(encoding)
        if has_bom:
            payload = b"\xef\xbb\xbf" + payload
        path.write_bytes(payload)
        changed_files += 1

    attribution_path = root / "ITERON_ATTRIBUTION.md"
    attribution_path.write_text(ATTRIBUTION, encoding="utf-8")
    reskin_path = root / "iteron-reskin.css"
    reskin_path.write_text(RESKIN_CSS, encoding="utf-8")

    # README gets a concise Iteron header without deleting original attribution.
    readme = root / "README.md"
    if readme.exists():
        current = readme.read_text(encoding="utf-8", errors="replace")
        if not current.startswith("# Iteron"):
            current = "# Iteron\n\nIteron is a rebranded, modified office suite. See [ITERON_ATTRIBUTION.md](ITERON_ATTRIBUTION.md).\n\n---\n\n" + current
            readme.write_text(current, encoding="utf-8")

    residue = find_residue(root)
    report_path = root / "ITERON_REBRAND_RESIDUE.json"
    report_path.write_text(json.dumps({
        "product": PRODUCT,
        "modification_date": MODIFICATION_DATE,
        "changed_files": changed_files,
        "policy": "OnlyOffice footprints retained only where legally/source-accurately required; product branding rebranded.",
        "residue": residue,
    }, indent=2), encoding="utf-8")
    print(f"Rebranded {changed_files} files. Residue report: {report_path}")
    print(f"Residual OnlyOffice references: {len(residue)} (see report; protected attribution is intentional).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

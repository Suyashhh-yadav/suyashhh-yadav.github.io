#!/usr/bin/env python3
"""Read-only portfolio repository audit. Writes report/source bundle to the OS temp folder."""
from __future__ import annotations

import os
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

def find_repository_root() -> Path:
    script_dir = Path(__file__).resolve().parent
    for candidate in (script_dir, *script_dir.parents):
        if (candidate / 'index.html').is_file() and (candidate / '.git').exists():
            return candidate
    return Path.cwd().resolve()


ROOT = find_repository_root()
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
OUT_DIR = Path(tempfile.gettempdir()) / f"portfolio-audit-{STAMP}"
OUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT = OUT_DIR / "portfolio-audit.txt"
BUNDLE = OUT_DIR / "portfolio-source-audit.zip"

TEXT_EXTENSIONS = {
    ".html", ".htm", ".css", ".js", ".mjs", ".cjs", ".py", ".bat", ".cmd",
    ".ps1", ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
    ".sql", ".sh", ".gitignore", ".gitattributes", ".editorconfig"
}
SPECIAL_TEXT_NAMES = {".gitignore", ".gitattributes", ".editorconfig", "requirements.txt", "makefile"}
EXCLUDED_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}
EXCLUDED_NAME_PARTS = {"secret", "credential", "token", "password", "private_key"}
MAX_TEXT_FILE = 1_000_000


def git(args: list[str]) -> str:
    try:
        proc = subprocess.run(
            ["git", *args], cwd=ROOT, text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False
        )
        return proc.stdout.strip() or "(no output)"
    except FileNotFoundError:
        return "Git executable not found."


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix() or "."


def walk_repo():
    for current, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
        base = Path(current)
        for name in sorted(dirs):
            p = base / name
            yield p, True
        for name in sorted(files):
            p = base / name
            yield p, False


entries = list(walk_repo())
lines: list[str] = []
lines += [
    "PORTFOLIO REPOSITORY AUDIT (READ ONLY)",
    f"Root: {ROOT}",
    f"Generated: {datetime.now().isoformat(timespec='seconds')}",
    "",
    "=== CURRENT GIT STATE ===",
    f"Branch: {git(['branch', '--show-current'])}",
    "\nGit status:\n" + git(["status", "--short", "--branch"]),
    "\nTracked files:\n" + git(["ls-files"]),
    "\nUntracked non-ignored files:\n" + git(["ls-files", "--others", "--exclude-standard"]),
    "\nRecent commits:\n" + git(["log", "-12", "--date=short", "--pretty=format:%h | %ad | %s"]),
    "",
    "=== COMPLETE LOCAL FILE / FOLDER INVENTORY (excluding .git and runtime caches) ===",
]
for path, is_dir in sorted(entries, key=lambda item: rel(item[0]).lower()):
    if is_dir:
        lines.append(f"[DIR]  {rel(path)}/")
    else:
        try:
            size = path.stat().st_size
        except OSError:
            size = -1
        lines.append(f"[FILE] {rel(path)} | {size} bytes")

text_files: list[Path] = []
for path, is_dir in entries:
    if is_dir or not path.is_file():
        continue
    low_name = path.name.lower()
    if any(part in low_name for part in EXCLUDED_NAME_PARTS):
        continue
    if low_name in SPECIAL_TEXT_NAMES or path.suffix.lower() in TEXT_EXTENSIONS:
        try:
            if path.stat().st_size <= MAX_TEXT_FILE:
                # Only include valid UTF-8-ish text files. Binary PDFs/images/data are excluded.
                path.read_text(encoding="utf-8")
                text_files.append(path)
        except (OSError, UnicodeDecodeError):
            pass

lines += ["", "=== SOURCE BUNDLE CONTENTS ==="]
lines.extend(rel(p) for p in sorted(text_files, key=lambda p: rel(p).lower()))
REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

with zipfile.ZipFile(BUNDLE, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    zf.write(REPORT, arcname="portfolio-audit.txt")
    for path in sorted(text_files, key=lambda p: rel(p).lower()):
        zf.write(path, arcname=f"source/{rel(path)}")

print("READ-ONLY AUDIT COMPLETE")
print(f"Repository: {ROOT}")
print(f"Report: {REPORT}")
print(f"Source bundle: {BUNDLE}")
print(f"Inventory entries: {len(entries)}")
print(f"Text source files bundled: {len(text_files)}")
print("No repository files were moved, renamed, edited, staged, or deleted.")

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


COMMON_FOLDER_NAMES = ("Documents", "Desktop", "Pictures", "Videos", "Downloads")


@dataclass
class ScanResult:
    file_count: int
    total_bytes: int
    errors: list[str]


def available_sources() -> list[Path]:
    """Return existing common folders under the current user's home directory."""
    home = Path.home()
    found: list[Path] = []
    for name in COMMON_FOLDER_NAMES:
        candidate = home / name
        if candidate.is_dir() and not candidate.is_symlink():
            found.append(candidate)
    return found


def scan_sources(sources: list[Path]) -> ScanResult:
    count = 0
    total = 0
    errors: list[str] = []
    for source in sources:
        if source.is_symlink():
            errors.append(f"Symbolic-link source skipped: {source}")
            continue
        root = source.resolve()
        if not root.is_dir():
            errors.append(f"Not a directory: {source}")
            continue
        for current, dirs, files in os.walk(root, followlinks=False):
            current_path = Path(current)
            dirs[:] = [
                name for name in dirs
                if not (current_path / name).is_symlink()
            ]
            for name in files:
                path = current_path / name
                try:
                    if path.is_symlink() or not path.is_file():
                        continue
                    count += 1
                    total += path.stat().st_size
                except OSError as exc:
                    errors.append(f"{path}: {exc}")
    return ScanResult(count, total, errors)

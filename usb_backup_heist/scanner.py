from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .paths import validate_sources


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


def scan_sources(
    sources: list[Path],
    excluded_paths: list[Path] | None = None,
) -> ScanResult:
    count = 0
    total = 0
    errors: list[str] = []

    try:
        roots = validate_sources(sources)
    except ValueError as exc:
        return ScanResult(0, 0, [str(exc)])

    def record_walk_error(exc: OSError) -> None:
        errors.append(f"Cannot read folder: {exc}")

    excluded: set[Path] = set()
    for item in excluded_paths or []:
        resolved = item.resolve()
        if any(resolved == root or root in resolved.parents for root in roots):
            excluded.add(resolved)

    for root in roots:
        for current, dirs, files in os.walk(
            root, followlinks=False, onerror=record_walk_error
        ):
            current_path = Path(current)
            dirs[:] = [
                name for name in dirs
                if not (current_path / name).is_symlink()
                and not any(
                    (current_path / name).resolve() == item
                    or item in (current_path / name).resolve().parents
                    for item in excluded
                )
            ]
            for name in files:
                path = current_path / name
                try:
                    resolved = path.resolve()
                    if any(resolved == item or item in resolved.parents for item in excluded):
                        continue
                    if path.is_symlink() or not path.is_file():
                        continue
                    count += 1
                    total += path.stat().st_size
                except OSError as exc:
                    errors.append(f"{path}: {exc}")
    return ScanResult(count, total, errors)

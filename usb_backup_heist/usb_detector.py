from __future__ import annotations

import os
import sys
from pathlib import Path


def detect_external_volumes() -> list[Path]:
    """Return likely removable/mounted-volume locations; users must verify the target."""
    candidates: list[Path] = []

    if sys.platform == "win32":
        try:
            import ctypes

            drive_mask = ctypes.windll.kernel32.GetLogicalDrives()
            for letter_index in range(26):
                if drive_mask & (1 << letter_index):
                    root = Path(f"{chr(65 + letter_index)}:\\")
                    drive_type = ctypes.windll.kernel32.GetDriveTypeW(str(root))
                    # DRIVE_REMOVABLE = 2. Fixed USB disks may not be classified as removable.
                    if drive_type == 2:
                        candidates.append(root)
        except (AttributeError, OSError):
            return []
    elif sys.platform == "darwin":
        mount_root = Path("/Volumes")
        if mount_root.is_dir():
            candidates.extend(
                item for item in mount_root.iterdir()
                if item.is_dir() and not item.is_symlink()
            )
    else:
        home = Path.home()
        roots = (
            Path("/media") / home.name,
            Path("/run/media") / home.name,
            Path("/mnt"),
        )
        for root in roots:
            if root.is_dir():
                candidates.extend(
                    item for item in root.iterdir()
                    if item.is_dir() and not item.is_symlink()
                )

    # Keep only existing directories and avoid duplicate paths.
    unique: dict[str, Path] = {}
    for item in candidates:
        try:
            resolved = item.resolve()
            if resolved.is_dir() and os.path.ismount(str(resolved)):
                unique[str(resolved)] = resolved
        except OSError:
            continue
    return list(unique.values())

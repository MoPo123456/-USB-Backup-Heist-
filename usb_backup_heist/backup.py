from __future__ import annotations

import hashlib
import os
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class BackupResult:
    copied: int
    skipped: int
    errors: int
    report_path: Path | None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_destination(source_root: Path, file_path: Path, destination: Path) -> Path:
    relative = file_path.relative_to(source_root)
    return destination / source_root.name / relative


def run_backup(sources: list[Path], destination: Path) -> BackupResult:
    copied = skipped = errors = 0
    report_lines = [
        "USB Backup Heist report",
        f"Created: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Destination: {destination}",
        "",
    ]

    for source in sources:
        source_root = source.resolve()
        for current, dirs, files in os.walk(source_root, followlinks=False):
            current_path = Path(current)
            dirs[:] = [d for d in dirs if not (current_path / d).is_symlink()]
            for name in files:
                original = current_path / name
                try:
                    if original.is_symlink() or not original.is_file():
                        skipped += 1
                        continue
                    target = _safe_destination(source_root, original, destination)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        skipped += 1
                        report_lines.append(f"SKIPPED (already exists): {original}")
                        continue

                    temporary = target.with_name(target.name + ".usb-backup-heist.tmp")
                    if temporary.exists():
                        skipped += 1
                        report_lines.append(f"SKIPPED (temporary file exists): {original}")
                        continue
                    shutil.copy2(original, temporary)
                    source_hash = sha256_file(original)
                    copied_hash = sha256_file(temporary)
                    if source_hash != copied_hash:
                        temporary.unlink(missing_ok=True)
                        errors += 1
                        report_lines.append(f"ERROR (hash mismatch): {original}")
                        continue
                    # Hard-link creation is atomic and fails if another file already exists.
                    try:
                        os.link(temporary, target)
                        temporary.unlink()
                    except FileExistsError:
                        temporary.unlink(missing_ok=True)
                        skipped += 1
                        report_lines.append(f"SKIPPED (destination appeared): {original}")
                        continue
                    except OSError:
                        # Fallback remains no-overwrite: check immediately before rename.
                        if target.exists():
                            temporary.unlink(missing_ok=True)
                            skipped += 1
                            continue
                        os.rename(temporary, target)
                    copied += 1
                    report_lines.append(f"VERIFIED {source_hash}  {original} -> {target}")
                except OSError as exc:
                    errors += 1
                    report_lines.append(f"ERROR {original}: {exc}")

    report_path = destination / f"USB-Backup-Heist-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.txt"
    try:
        report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    except OSError:
        errors += 1
        report_path = None
    return BackupResult(copied, skipped, errors, report_path)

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


def _publish_without_overwrite(temporary: Path, target: Path) -> bool:
    """Publish a verified temp file without ever replacing an existing target."""
    try:
        os.link(temporary, target)
        temporary.unlink()
        return True
    except FileExistsError:
        temporary.unlink(missing_ok=True)
        return False
    except OSError:
        # FAT/exFAT and some filesystems do not support hard links. O_EXCL
        # provides a portable no-overwrite fallback, even if publication is not atomic.
        try:
            descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            temporary.unlink(missing_ok=True)
            return False
        try:
            with os.fdopen(descriptor, "wb") as output, temporary.open("rb") as source:
                shutil.copyfileobj(source, output)
            shutil.copystat(temporary, target)
        except OSError:
            target.unlink(missing_ok=True)
            raise
        temporary.unlink(missing_ok=True)
        return True


def run_backup(sources: list[Path], destination: Path) -> BackupResult:
    destination = destination.resolve()
    if not destination.is_dir():
        raise ValueError("Backup destination must be an existing directory.")

    source_roots: list[Path] = []
    for source in sources:
        if source.is_symlink():
            raise ValueError(f"Symbolic-link source is not allowed: {source}")
        root = source.resolve()
        if not root.is_dir():
            raise ValueError(f"Source is not an existing directory: {source}")
        if destination == root or root in destination.parents:
            raise ValueError(f"Destination cannot be the same as or inside source: {source}")
        source_roots.append(root)

    copied = skipped = errors = 0
    report_lines = [
        "USB Backup Heist report",
        f"Created: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Destination: {destination}",
        "",
    ]

    for source_root in source_roots:
        for current, dirs, files in os.walk(source_root, followlinks=False):
            current_path = Path(current)
            dirs[:] = [d for d in dirs if not (current_path / d).is_symlink()]
            for name in files:
                original = current_path / name
                temporary: Path | None = None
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
                    temporary_hash = sha256_file(temporary)
                    if source_hash != temporary_hash:
                        temporary.unlink(missing_ok=True)
                        errors += 1
                        report_lines.append(f"ERROR (temporary hash mismatch): {original}")
                        continue

                    if not _publish_without_overwrite(temporary, target):
                        skipped += 1
                        report_lines.append(f"SKIPPED (destination appeared): {original}")
                        continue
                    temporary = None

                    if sha256_file(target) != source_hash:
                        target.unlink(missing_ok=True)
                        errors += 1
                        report_lines.append(f"ERROR (final hash mismatch): {original}")
                        continue

                    copied += 1
                    report_lines.append(f"VERIFIED {source_hash}  {original} -> {target}")
                except OSError as exc:
                    if temporary is not None:
                        temporary.unlink(missing_ok=True)
                    errors += 1
                    report_lines.append(f"ERROR {original}: {exc}")

    report_path = destination / f"USB-Backup-Heist-report-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.txt"
    try:
        report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    except OSError:
        errors += 1
        report_path = None
    return BackupResult(copied, skipped, errors, report_path)

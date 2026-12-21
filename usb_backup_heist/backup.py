from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

from .paths import validate_sources, validate_destination


@dataclass
class BackupResult:
    copied: int
    skipped: int
    errors: int
    report_path: Path | None
    destination_lost: bool = False


ProgressCallback = Callable[[int, int, Path, str], None]


def _is_excluded(path: Path, excluded_paths: set[Path]) -> bool:
    """Return True when a path is explicitly excluded or inside an excluded folder."""
    return any(path == excluded or excluded in path.parents for excluded in excluded_paths)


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
    """Publish a verified temp file without replacing an existing target.

    Hard-link publication is atomic where supported. The exclusive-create
    fallback is intended for filesystems such as FAT/exFAT; if interrupted,
    it removes the incomplete destination before propagating the failure.
    """
    try:
        os.link(temporary, target)
    except FileExistsError:
        temporary.unlink(missing_ok=True)
        return False
    except OSError:
        # Some removable filesystems do not support hard links. O_EXCL
        # reserves the name without overwriting a file created by another app.
        try:
            descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            temporary.unlink(missing_ok=True)
            return False

        try:
            with os.fdopen(descriptor, "wb") as output:
                with temporary.open("rb") as source:
                    shutil.copyfileobj(source, output)
                output.flush()
                os.fsync(output.fileno())
            shutil.copystat(temporary, target)
        except BaseException:
            # Do not leave a partial file that could be mistaken for a backup.
            try:
                target.unlink(missing_ok=True)
            except OSError:
                pass
            raise

    # The destination is complete. A cleanup failure must not turn a
    # successfully published backup into a reported copy failure.
    try:
        temporary.unlink(missing_ok=True)
    except OSError:
        pass
    return True


def run_backup(
    sources: list[Path],
    destination: Path,
    progress_callback: ProgressCallback | None = None,
    total_files: int | None = None,
    excluded_paths: list[Path] | None = None,
) -> BackupResult:
    source_roots = validate_sources(sources)
    destination = validate_destination(destination, source_roots)
    excluded: set[Path] = set()
    for item in excluded_paths or []:
        resolved = item.resolve()
        if any(resolved == root or root in resolved.parents for root in source_roots):
            excluded.add(resolved)

    copied = skipped = errors = processed = 0
    destination_lost = False
    report_lines = [
        "USB Backup Heist report",
        f"Created: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Destination: {destination}",
        "",
        "User exclusions:",
    ]
    report_lines.extend(f"EXCLUDED BY USER: {item}" for item in sorted(excluded, key=str))
    if not excluded:
        report_lines.append("(none)")
    report_lines.append("")

    def notify(path: Path, status: str, *, advance: bool = True) -> None:
        nonlocal processed, errors
        if advance:
            processed += 1
        if progress_callback is not None:
            try:
                progress_callback(processed, total_files or 0, path, status)
            except Exception as exc:
                # A UI/progress failure must not interrupt an active backup.
                errors += 1
                report_lines.append(f"ERROR (progress callback for {path}): {exc}")

    for source_root in source_roots:
        def record_walk_error(exc: OSError) -> None:
            nonlocal errors
            errors += 1
            report_lines.append(f"ERROR while scanning {source_root}: {exc}")

        for current, dirs, files in os.walk(
            source_root, followlinks=False, onerror=record_walk_error
        ):
            current_path = Path(current)
            dirs[:] = [
                d for d in dirs
                if not (current_path / d).is_symlink()
                and not _is_excluded((current_path / d).resolve(), excluded)
            ]
            for name in files:
                original = current_path / name
                temporary: Path | None = None
                if not destination.is_dir():
                    destination_lost = True
                    report_lines.append(
                        "FATAL: destination became unavailable; remaining files were not attempted."
                    )
                    break
                try:
                    if _is_excluded(original.resolve(), excluded):
                        skipped += 1
                        report_lines.append(f"SKIPPED (user excluded): {original}")
                        notify(original, "skipped", advance=False)
                        continue
                    if original.is_symlink() or not original.is_file():
                        skipped += 1
                        report_lines.append(f"SKIPPED (not a regular file): {original}")
                        notify(original, "skipped", advance=False)
                        continue
                    target = _safe_destination(source_root, original, destination)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        skipped += 1
                        report_lines.append(f"SKIPPED (already exists): {original}")
                        notify(original, "skipped")
                        continue

                    descriptor, temporary_name = tempfile.mkstemp(
                        prefix="." + target.name + ".",
                        suffix=".usb-backup-heist.tmp",
                        dir=target.parent,
                    )
                    os.close(descriptor)
                    temporary = Path(temporary_name)
                    shutil.copy2(original, temporary)
                    source_hash = sha256_file(original)
                    temporary_hash = sha256_file(temporary)
                    if source_hash != temporary_hash:
                        temporary.unlink(missing_ok=True)
                        errors += 1
                        report_lines.append(f"ERROR (temporary hash mismatch): {original}")
                        notify(original, "error")
                        continue

                    if not _publish_without_overwrite(temporary, target):
                        skipped += 1
                        report_lines.append(f"SKIPPED (destination appeared): {original}")
                        notify(original, "skipped")
                        continue
                    temporary = None

                    if sha256_file(target) != source_hash:
                        target.unlink(missing_ok=True)
                        errors += 1
                        report_lines.append(f"ERROR (final hash mismatch): {original}")
                        notify(original, "error")
                        continue

                    copied += 1
                    report_lines.append(f"VERIFIED {source_hash}  {original} -> {target}")
                    notify(original, "verified")
                except OSError as exc:
                    if temporary is not None:
                        try:
                            temporary.unlink(missing_ok=True)
                        except OSError:
                            pass
                    errors += 1
                    report_lines.append(f"ERROR {original}: {exc}")
                    notify(original, "error")
                    if not destination.is_dir():
                        destination_lost = True
                        report_lines.append(
                            "FATAL: destination became unavailable; remaining files were not attempted."
                        )
                        break
            if destination_lost:
                break

    report_lines.extend([
        "",
        "Summary",
        f"Copied and verified: {copied}",
        f"Skipped: {skipped}",
        f"Errors: {errors}",
        f"Destination lost: {destination_lost}",
    ])
    if not destination.is_dir() and not destination_lost:
        destination_lost = True
        report_lines.append(
            "FATAL: destination became unavailable before the report could be saved."
        )
    report_path = destination / f"USB-Backup-Heist-report-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.txt"
    try:
        report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    except OSError:
        errors += 1
        if not destination.is_dir():
            destination_lost = True
        report_path = None
    return BackupResult(copied, skipped, errors, report_path, destination_lost)

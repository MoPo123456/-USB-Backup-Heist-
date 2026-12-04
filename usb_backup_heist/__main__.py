from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

from .backup import run_backup
from .scanner import available_sources, scan_sources
from .usb_detector import detect_external_volumes


BANNER = r"""
  __  __ ____  ____    ____             _                _    _      _
 |  \/  |  _ \/ ___|  | __ )  __ _  ___| | ___   _ _ __ | | _| |__  | |__   ___
 | |\/| | |_) \___ \  |  _ \ / _` |/ __| |/ / | | | '_ \| |/ / '_ \ | '_ \ / _ \
 | |  | |  __/ ___) | | |_) | (_| | (__|   <| |_| | | | |   <| | | || |_) |  __/
 |_|  |_|_|   |____/  |____/ \__,_|\___|_|\_\\__,_|_| |_|_|\_\_| |_||_.__/ \___|

                    THE BACKUP HEIST — authorized access only
"""


def ask_indices(options: list[Path]) -> list[Path]:
    print("\nChoose the folders to back up (comma-separated numbers).")
    for index, path in enumerate(options, start=1):
        print(f"  {index}. {path.name}  [{path}]")
    print("  A. All listed folders")
    print("  Q. Quit")
    while True:
        answer = input("> ").strip().lower()
        if answer == "q":
            return []
        if answer == "a":
            return options
        try:
            numbers = sorted({int(part.strip()) for part in answer.split(",")})
            if numbers and all(1 <= n <= len(options) for n in numbers):
                return [options[n - 1] for n in numbers]
        except ValueError:
            pass
        print("Invalid selection. Example: 1,3")


def main() -> int:
    print(BANNER)
    print("The police are watching: nothing is copied without your confirmation.\n")
    print(f"Operating system: {sys.platform}")
    print(f"Current user home: {Path.home()}")

    sources = available_sources()
    if not sources:
        print("\nNo standard personal folders were found. Nothing to do.")
        return 0

    selected = ask_indices(sources)
    if not selected:
        print("Operation cancelled.")
        return 0

    print("\nScanning selected folders...")
    scan = scan_sources(selected)
    print(f"Files found: {scan.file_count}")
    print(f"Approximate total: {scan.total_bytes / (1024 * 1024):.2f} MiB")
    if scan.errors:
        print(f"Scan warnings: {len(scan.errors)}")

    print("\nPossible external-volume locations (verify the drive yourself):")
    candidates = detect_external_volumes()
    if candidates:
        for candidate in candidates:
            try:
                usage = shutil.disk_usage(candidate)
                free_gib = usage.free / (1024 ** 3)
                print(f"  {candidate} — {free_gib:.2f} GiB free")
            except OSError:
                print(f"  {candidate}")
    else:
        print("  No likely external volume found. You can still enter its mounted path.")

    print("\nEnter the full path of the mounted USB drive / backup folder.")
    print("Examples: E:\\ on Windows, /Volumes/MY_USB on macOS, /media/user/MY_USB on Linux.")
    destination_text = input("Destination path (blank to cancel): ").strip().strip('"')
    if not destination_text:
        print("Operation cancelled.")
        return 0
    destination = Path(os.path.expandvars(os.path.expanduser(destination_text))).resolve()

    if not destination.exists() or not destination.is_dir():
        print("Destination does not exist or is not a directory. Create/mount it first.")
        return 2
    for source in selected:
        resolved = source.resolve()
        if destination == resolved or resolved in destination.parents:
            print(f"Unsafe destination: it is the same as or inside source folder {source}.")
            return 2

    try:
        free_bytes = shutil.disk_usage(destination).free
        print(f"Destination free space: {free_bytes / (1024 ** 3):.2f} GiB")
        if scan.total_bytes > free_bytes:
            print("WARNING: the selected files are larger than the available free space.")
    except OSError as exc:
        print(f"Could not read destination free space: {exc}")

    print("\n--- OPERATION PLAN ---")
    for source in selected:
        print(f"  SOURCE: {source}")
    print(f"  TARGET: {destination}")
    print(f"  FILES:  {scan.file_count}")
    print("  POLICY: never overwrite; skip symbolic links; verify SHA-256")
    print("\nCheck that the target is the USB drive you intend to use.")
    if input("Type BACKUP to confirm and start copying: ").strip() != "backup":
        print("Operation cancelled. No files copied.")
        return 0

    result = run_backup(selected, destination)
    print("\n--- RESULT ---")
    print(f"Copied and verified: {result.copied}")
    print(f"Skipped (already exists / unsupported): {result.skipped}")
    print(f"Errors: {result.errors}")
    if result.report_path:
        print(f"Report: {result.report_path}")
    print("\nHeist complete. Keep your backup drive safe.")
    return 0 if result.errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

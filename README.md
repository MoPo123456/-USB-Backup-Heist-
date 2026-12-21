# USB Backup Heist

A portable, cross-platform personal backup utility for Windows, macOS and Linux. The playful "thief vs. police" theme is cosmetic: every scan and copy is visible and requires the user's confirmation.

## Current status

**Core engine and first graphical interface implemented. Windows local build automation is prepared; platform testing and release validation are still pending.** The Python engine remains shared by the command-line and graphical editions.

## Requirements

- Python 3.10 or newer
- A writable destination folder or external drive
- CLI: no third-party runtime packages
- GUI: optional PySide6

## Run

### Command line

```bash
python -m usb_backup_heist
```

### Graphical interface

Install the optional GUI dependency:

```bash
python -m pip install -e ".[gui]"
```

Then launch:

```bash
usb-backup-heist-gui
```

The original command-line launcher remains available on all supported operating systems.

### Portable launchers

From the extracted repository folder, double-click `BACKUP.bat` on Windows, `BACKUP.command` on macOS, or run `./BACKUP.sh` on Linux. These launchers verify that Python 3.10+ is available.

For the optional GUI, use `BACKUP_GUI.bat`, `BACKUP_GUI.command`, or `./BACKUP_GUI.sh` after installing PySide6. See [docs/PORTABLE.md](docs/PORTABLE.md).

These are portable project launchers, not standalone executables: Python must already be installed. Self-contained native packages remain a separate roadmap item.

### Standalone packages (manual local build)

For self-contained Windows output, run `BUILD_WINDOWS.bat` locally. For macOS/Linux, follow [docs/BUILD.md](docs/BUILD.md) and build on the target OS. PyInstaller packages must be built and tested separately on Windows, macOS and Linux. No GitHub Actions are used.

## Current features

- Explicit source-folder selection and validation.
- Hints for likely mounted external volumes; the user must verify the destination.
- Destination space checks in the CLI.
- Copy without overwriting existing files.
- Unique temporary files and SHA-256 verification of temporary and final copies.
- Local timestamped reports, including the explicit list of user-defined exclusions.
- Per-file progress callback.
- PySide6 GUI with source selection, asynchronous scanning, destination selection, explicit confirmation, background backup worker and progress display.
- File explorer with explicit file/folder exclusions applied to analysis, backup and reports.
- Local preference persistence for source folders, destination, exclusions and window geometry/state.

## Safety and privacy

- No network access or telemetry.
- No stealth, persistence, autorun installation, privilege escalation, or credential collection.
- Only folders explicitly selected by the current user are considered.
- Symbolic links are skipped.
- Existing destination files are never overwritten.
- The destination must be separate from selected source folders.
- Backups can contain sensitive personal information; verify source and destination before confirming.

## Development and tests

Run locally:

```bash
python -m unittest discover -s tests -v
```

No GitHub Actions are used or required. GUI and engine tests must be run locally on each supported operating system before claiming platform compatibility.

## Roadmap

- [x] Cross-platform Python project foundation
- [x] Safe copy engine, SHA-256 verification and local report
- [x] Per-file progress callback
- [x] First graphical interface and NoderCode brand integration
- [x] Graphical explorer, search and functional file/folder exclusions
- [x] Local settings persistence for sources, destination, exclusions and window state
- [ ] Improve removable-drive identification on each OS
- [ ] Execute local unit tests and Windows 10 GUI/CLI package validation
- [ ] Local tests on macOS and Linux
- [x] Portable CLI and optional GUI launchers with Python/dependency checks
- [x] Local PyInstaller entry points, manual build guide and Windows one-session build script added; native packages still require per-OS builds and validation

## License

License not selected yet. Until one is added, all rights are reserved by the repository owner.

# USB Backup Heist

A portable, cross-platform personal backup utility for Windows, macOS and Linux. The playful "thief vs. police" theme is cosmetic: every scan and copy is visible and requires the user's confirmation.

## Current status

**Foundation / MVP in progress.** The first implementation is a Python command-line application. It does not upload data, run in the background, elevate privileges, or inspect other users' profiles.

## Requirements

- Python 3.10 or newer
- A writable external drive or other backup destination
- No third-party Python packages are required for the initial version

## Run

From the repository root:

- **Windows:** double-click `BACKUP.bat`
- **macOS:** run `bash BACKUP.command` from Terminal (or make it executable with `chmod +x BACKUP.command` and open it)
- **Linux:** run `bash BACKUP.sh` (or make it executable with `chmod +x BACKUP.sh`)

Alternatively:

```bash
python -m usb_backup_heist
```

## What the initial version does

1. Shows common folders in the current user's home directory.
2. Lets the user explicitly choose which folders to include.
3. Asks the user to enter an existing backup destination, such as a mounted USB drive.
4. Displays the planned operation and asks for confirmation before copying.
5. Copies regular files without overwriting existing files.
6. Skips symbolic links and reports errors.
7. Verifies copied files with SHA-256.
8. Writes a local text report inside the backup folder.

The destination is never guessed and no copy begins until the user confirms the plan.

## Safety and privacy

- No network access or telemetry.
- No stealth, persistence, autorun installation, privilege escalation, or credential collection.
- Only folders explicitly selected by the current user are considered.
- Symbolic links are skipped to avoid unexpectedly following paths outside the selected folders.
- Existing destination files are never overwritten.
- The destination must not be the same as, or inside, a selected source folder.
- Review the selected folders and destination before confirming. Backups can contain sensitive personal information.

## Development

Run the test suite with:

```bash
python -m unittest discover -s tests -v
```

No GitHub Actions are used or required. Tests are run locally on each supported operating system.

## Roadmap

- [x] Cross-platform Python project foundation
- [x] Explicit folder selection and destination confirmation
- [x] Copy without overwriting, SHA-256 verification and report
- [ ] Improved removable-drive discovery and destination guidance
- [ ] Themed interactive interface and animation
- [ ] Local tests on Windows, macOS and Linux
- [ ] Native portable packages built separately on each OS

## License

License not selected yet. Until one is added, all rights are reserved by the repository owner.

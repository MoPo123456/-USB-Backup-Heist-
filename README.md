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
- **macOS:** run `bash BACKUP.command` from Terminal
- **Linux:** run `bash BACKUP.sh`

Alternatively:

```bash
python -m usb_backup_heist
```

## Current features

1. Lists common personal folders in the current user's home directory.
2. Allows adding another folder by entering its full path.
3. Rejects duplicate, nested, missing, symbolic-link, and same-name source folders that could collide in the backup.
4. Shows likely mounted external volumes as hints; the user must identify the correct destination.
5. Displays available destination space and warns if the estimate is insufficient.
6. Requires the user to review the operation and type `BACKUP` before copying.
7. Copies regular files without overwriting existing files.
8. Skips symbolic links and records filesystem errors.
9. Uses uniquely created temporary files and verifies temporary and final copies with SHA-256.
10. Displays per-file progress in the terminal and supports a callback for a future graphical interface.
11. Writes a timestamped local report inside the backup destination.

The destination is never guessed and no copy begins until the user confirms the plan.

## Safety and privacy

- No network access or telemetry.
- No stealth, persistence, autorun installation, privilege escalation, or credential collection.
- Only folders explicitly selected by the current user are considered.
- Symbolic links are skipped to avoid unexpectedly following paths outside selected folders.
- Existing destination files are never overwritten.
- The destination must be separate from selected source folders; it cannot be their parent or child.
- Review the selected folders and destination before confirming. Backups can contain sensitive personal information.

## Development and tests

Run locally:

```bash
python -m unittest discover -s tests -v
```

No GitHub Actions are used or required. Tests must be run locally on each supported operating system before claiming platform compatibility.

## Roadmap

- [x] Cross-platform Python project foundation
- [x] Explicit folder selection and destination confirmation
- [x] Custom folder selection and path validation
- [x] Copy without overwriting, SHA-256 verification and report
- [x] Initial external-volume discovery hints
- [x] Per-file progress callback
- [ ] More reliable removable-drive identification on each OS
- [ ] Themed interactive interface and animation (awaiting design reference)
- [ ] Local tests on Windows, macOS and Linux
- [ ] Native portable packages built separately on each OS

## License

License not selected yet. Until one is added, all rights are reserved by the repository owner.

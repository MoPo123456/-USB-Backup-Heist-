# Portable launchers

USB Backup Heist currently ships as a portable Python project folder. Extract or clone the repository, keep its folder structure intact, and launch it from the project root.

## Requirements

- Python 3.10 or newer.
- CLI: Python standard library only; no third-party packages required.
- GUI: optional PySide6 dependency.

The launchers check the Python version before starting and print a clear diagnostic if the interpreter is missing or too old.

## Command-line edition

| Operating system | Launcher |
|---|---|
| Windows | `BACKUP.bat` |
| macOS | `BACKUP.command` |
| Linux | `BACKUP.sh` |

On Linux, if execution permission is missing, run `chmod +x BACKUP.sh` once, then launch it.

## Graphical edition

Install the optional GUI dependency once:

```bash
python -m pip install -e ".[gui]"
```

Then use:

| Operating system | Launcher |
|---|---|
| Windows | `BACKUP_GUI.bat` |
| macOS | `BACKUP_GUI.command` |
| Linux | `BACKUP_GUI.sh` |

The GUI launchers check for PySide6 and explain how to install it if missing.

## Important distinction

These launchers are portable entry points, not self-contained executables. They require a compatible Python installation on the computer. Native standalone packages for Windows, macOS and Linux are a later milestone and must be built and validated separately on each operating system.

No launcher installs itself, adds startup tasks, requests administrator privileges, or copies data automatically. A backup still requires the user's explicit confirmation inside the application.

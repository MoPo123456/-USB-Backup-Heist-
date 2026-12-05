# Portable launchers

USB Backup Heist currently ships as a portable Python project folder. Extract or clone the repository, keep its folder structure intact, and launch it from the project root.

## Requirements

- Python 3.10 or newer.
- CLI: Python standard library only; no third-party packages required.
- GUI: optional PySide6 dependency. Install with `python -m pip install -r requirements-gui.txt` or `python -m pip install -e ".[gui]"`.

The launchers check the Python version before starting and print a clear diagnostic if the interpreter is missing or too old.

## Command-line edition

| Operating system | Launcher |
|---|---|
| Windows | `BACKUP.bat` |
| macOS | `BACKUP.command` |
| Linux | `BACKUP.sh` |

On macOS/Linux, if execution permission is missing, run this once from the repository root:

```bash
chmod +x BACKUP.sh BACKUP.command BACKUP_GUI.sh BACKUP_GUI.command
```

Then launch the appropriate script. macOS may also require allowing the downloaded command file to run in Finder or launching it from Terminal, depending on system security settings.

## Graphical edition

Install the optional GUI dependency once:

```bash
python -m pip install -r requirements-gui.txt
```

Then use:

| Operating system | Launcher |
|---|---|
| Windows | `BACKUP_GUI.bat` |
| macOS | `BACKUP_GUI.command` |
| Linux | `BACKUP_GUI.sh` |

The GUI launchers check for PySide6 and explain how to install it if missing.

## Standalone packages

The project includes local PyInstaller entry points. See [BUILD.md](BUILD.md) for manual build instructions. Native packages must be built and validated separately on each target operating system; the repository launchers themselves are not standalone executables.

No launcher installs itself, adds startup tasks, requests administrator privileges, or copies data automatically. A backup still requires the user's explicit confirmation inside the application.

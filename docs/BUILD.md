# Building standalone packages locally

USB Backup Heist can be packaged with PyInstaller. Builds are **manual and local**: create each package on the operating system it targets. A Windows build is not a substitute for a macOS or Linux build.

## 1. Prepare an isolated environment

Python 3.10 or newer is required. From the repository root:

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
```

## 2. Build the CLI edition

```bash
python -m PyInstaller --noconfirm --clean --onedir --name USB-Backup-Heist-CLI build_cli.py
```

The output is placed under `dist/USB-Backup-Heist-CLI/`. Run the generated executable from that folder. Keep the complete output folder together when moving it to another computer.

## 3. Build the graphical edition

Install the GUI dependency in the same environment:

```bash
python -m pip install -r requirements-gui.txt
```

Then build:

### Windows

```powershell
python -m PyInstaller --noconfirm --clean --onedir --windowed --name USB-Backup-Heist-GUI --collect-data usb_backup_heist build_gui.py
```

### macOS / Linux

```bash
python -m PyInstaller --noconfirm --clean --onedir --name USB-Backup-Heist-GUI --collect-data usb_backup_heist build_gui.py
```

The output is placed under `dist/USB-Backup-Heist-GUI/`. On macOS/Linux this command keeps console diagnostics available; a polished macOS app bundle and code signing are separate release tasks.

## 4. Windows one-session build

On a Windows 10/11 PC with Python 3.10+ and internet access for installing build dependencies, run `BUILD_WINDOWS.bat` from the repository root. The script creates `.venv` if needed, installs the GUI/build dependencies, runs the unit tests, then builds both editions.

Expected output:

- `dist\\USB-Backup-Heist-CLI\\USB-Backup-Heist-CLI.exe`
- `dist\\USB-Backup-Heist-GUI\\USB-Backup-Heist-GUI.exe`

Distribute each complete output folder, not only the `.exe`. The GUI build collects the package data used by the NoderCode logo. If the script stops at tests, fix the failing tests before packaging. If it stops during PyInstaller, retain the console output for diagnosis.

## 5. Validation before distribution

- Launch the packaged CLI and GUI on the same OS where each was built.
- Test with disposable source files and a separate empty destination.
- Confirm that the explicit `BACKUP` confirmation is required.
- Confirm existing destination files are not overwritten.
- Confirm SHA-256 verification and the local report.
- Confirm exclusions and progress reporting.
- Test a removable drive formatted with a filesystem that does not support hard links (for example FAT/exFAT).
- Repeat the tests on each target OS. Do not claim cross-platform validation based on a build from only one OS.

## Important

- These commands do not use GitHub Actions or any hosted CI runner.
- PyInstaller packages must be built separately on Windows, macOS and Linux.
- The `--onedir` layout is chosen for easier diagnostics and fewer single-file extraction surprises. Distribute the entire output directory.
- Builds are not signed. Windows SmartScreen and macOS Gatekeeper may show warnings until a proper signing/notarization process is established.
- Never test against important personal data. Use disposable test folders and verify the destination before confirming.

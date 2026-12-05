#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
PYTHON=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
    PYTHON="$candidate"
    break
  fi
done
if [ -z "$PYTHON" ]; then
  echo "[ERROR] Python 3.10 or newer was not found."
  read -r -p "Press Enter to close..."
  exit 1
fi
if ! "$PYTHON" -c 'import PySide6' >/dev/null 2>&1; then
  echo "[ERROR] Optional GUI dependency PySide6 is missing."
  echo "Install it with: $PYTHON -m pip install -e '.[gui]'"
  read -r -p "Press Enter to close..."
  exit 1
fi
"$PYTHON" -m usb_backup_heist.ui.main
STATUS=$?
if [ "$STATUS" -ne 0 ]; then
  echo "USB Backup Heist GUI exited with status $STATUS."
  read -r -p "Press Enter to close..."
fi
exit "$STATUS"

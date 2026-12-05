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
  echo "Install Python 3.10+ and run this launcher again."
  read -r -p "Press Enter to close..."
  exit 1
fi
echo "Starting USB Backup Heist..."
"$PYTHON" -m usb_backup_heist
STATUS=$?
if [ "$STATUS" -ne 0 ]; then
  echo "USB Backup Heist exited with status $STATUS."
  read -r -p "Press Enter to close..."
fi
exit "$STATUS"

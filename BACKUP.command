#!/bin/bash
set -e
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then
  exec python3 -m usb_backup_heist
fi
echo "Python 3.10 or newer was not found. Install Python 3 and try again."
read -r -p "Press Enter to close..."

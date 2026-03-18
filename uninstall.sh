#!/bin/bash
# uninstall.sh — Remove Battery Limit system tray app
# Run with: sudo ./uninstall.sh

set -euo pipefail

INSTALL_DIR="/opt/batterylimit"
POLICY_FILE="/usr/share/polkit-1/actions/com.github.batterylimit.policy"

if [ "$(id -u)" -ne 0 ]; then
    echo "Error: This script must be run as root (use sudo)." >&2
    echo "Usage: sudo ./uninstall.sh" >&2
    exit 1
fi

REAL_USER="${SUDO_USER:-$USER}"
REAL_HOME=$(eval echo "~$REAL_USER")
AUTOSTART_FILE="$REAL_HOME/.config/autostart/batterylimit.desktop"

echo "Uninstalling Battery Limit..."

# Kill running instance
pkill -f "batterylimit.py" 2>/dev/null || true

# Remove installed files
rm -rf "$INSTALL_DIR"
rm -f "$POLICY_FILE"
rm -f "$AUTOSTART_FILE"

echo "Uninstallation complete."
echo "Note: User config at $REAL_HOME/.config/batterylimit/ was kept."
echo "Remove it manually if you want a clean uninstall."

#!/bin/bash
# install.sh — Install Battery Limit system tray app
# Run with: sudo ./install.sh

set -euo pipefail

INSTALL_DIR="/opt/batterylimit"
POLICY_DIR="/usr/share/polkit-1/actions"
AUTOSTART_DIR="$HOME/.config/autostart"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ "$(id -u)" -ne 0 ]; then
    echo "Error: This script must be run as root (use sudo)." >&2
    echo "Usage: sudo ./install.sh" >&2
    exit 1
fi

# Get the actual user (not root) for autostart setup
REAL_USER="${SUDO_USER:-$USER}"
REAL_HOME=$(eval echo "~$REAL_USER")
AUTOSTART_DIR="$REAL_HOME/.config/autostart"

echo "Installing Battery Limit..."

# Create install directory
mkdir -p "$INSTALL_DIR"

# Copy application files
cp "$SCRIPT_DIR/batterylimit.py" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/batterylimit-set.sh" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/batterylimit-set.sh"
chmod +x "$INSTALL_DIR/batterylimit.py"

# Install PolicyKit policy
mkdir -p "$POLICY_DIR"
cp "$SCRIPT_DIR/com.github.batterylimit.policy" "$POLICY_DIR/"

# Create autostart entry for the real user
mkdir -p "$AUTOSTART_DIR"
cp "$SCRIPT_DIR/batterylimit.desktop" "$AUTOSTART_DIR/"
chown "$REAL_USER:$REAL_USER" "$AUTOSTART_DIR/batterylimit.desktop"

echo "Installation complete!"
echo "  App installed to: $INSTALL_DIR"
echo "  PolicyKit policy: $POLICY_DIR/com.github.batterylimit.policy"
echo "  Autostart entry:  $AUTOSTART_DIR/batterylimit.desktop"
echo ""
echo "Starting Battery Limit..."

# Launch the app as the real user, preserving display environment
REAL_DISPLAY=$(who | grep "$REAL_USER" | head -1 | grep -oP '\(:\d+\)' | tr -d '()') || true
REAL_DISPLAY="${REAL_DISPLAY:-:0}"
REAL_DBUS="unix:path=/run/user/$(id -u "$REAL_USER")/bus"

su "$REAL_USER" -c "DISPLAY=$REAL_DISPLAY DBUS_SESSION_BUS_ADDRESS=$REAL_DBUS nohup python3 $INSTALL_DIR/batterylimit.py &>/dev/null &"
echo "Battery Limit is running in the system tray."

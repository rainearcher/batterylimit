#!/bin/bash
# batterylimit-set.sh — Root helper to write battery charge threshold
# Called via pkexec from the main app. Validates input before writing.

set -euo pipefail

SYSFS_PATH="/sys/class/power_supply/BAT0/charge_control_end_threshold"

if [ $# -ne 1 ]; then
    echo "Usage: $0 <percentage>" >&2
    exit 1
fi

VALUE="$1"

# Validate: must be an integer between 1 and 100
if ! [[ "$VALUE" =~ ^[0-9]+$ ]]; then
    echo "Error: value must be a positive integer" >&2
    exit 1
fi

if [ "$VALUE" -lt 1 ] || [ "$VALUE" -gt 100 ]; then
    echo "Error: value must be between 1 and 100" >&2
    exit 1
fi

if [ ! -f "$SYSFS_PATH" ]; then
    echo "Error: $SYSFS_PATH not found" >&2
    exit 1
fi

echo "$VALUE" > "$SYSFS_PATH"
echo "Battery charge limit set to ${VALUE}%"

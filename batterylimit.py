#!/usr/bin/env python3
"""Battery Limit — System tray app to toggle battery charge limit presets."""

import json
import os
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import AyatanaAppIndicator3, GLib, Gtk

APP_ID = "batterylimit"
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".config", "batterylimit")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
HELPER_SCRIPT = "/opt/batterylimit/batterylimit-set.sh"

DEFAULT_CONFIG = {
    "presets": [80, 100],
    "battery_path": "/sys/class/power_supply/BAT0/charge_control_end_threshold",
}


def load_config():
    """Load config from file, creating defaults if missing."""
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r") as f:
                user_config = json.load(f)
            config = {**DEFAULT_CONFIG, **user_config}
            return config
        except (json.JSONDecodeError, OSError):
            pass
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(DEFAULT_CONFIG, f, indent=2)
    return dict(DEFAULT_CONFIG)


def read_current_threshold(battery_path):
    """Read current charge threshold from sysfs."""
    try:
        with open(battery_path, "r") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return None


def set_threshold(value):
    """Set charge threshold via pkexec helper script."""
    try:
        result = subprocess.run(
            ["pkexec", HELPER_SCRIPT, str(value)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode == 0, result.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "Timeout waiting for authentication"
    except FileNotFoundError:
        return False, f"Helper script not found: {HELPER_SCRIPT}"


class BatteryLimitApp:
    def __init__(self):
        self.config = load_config()
        self.presets = sorted(self.config["presets"])
        self.battery_path = self.config["battery_path"]
        self.current_value = read_current_threshold(self.battery_path)
        self.radio_items = {}

        self.indicator = AyatanaAppIndicator3.Indicator.new(
            APP_ID,
            "battery",
            AyatanaAppIndicator3.IndicatorCategory.HARDWARE,
        )
        self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self._update_label()

        self.menu = self._build_menu()
        self.indicator.set_menu(self.menu)

    def _update_label(self):
        """Update indicator label with current threshold."""
        if self.current_value is not None:
            self.indicator.set_label(f"{self.current_value}%", "100%")
        else:
            self.indicator.set_label("??%", "100%")

    def _build_menu(self):
        menu = Gtk.Menu()

        group = []
        for preset in self.presets:
            item = Gtk.RadioMenuItem.new_with_label(group, f"{preset}%")
            group = item.get_group()
            if self.current_value == preset:
                item.set_active(True)
            item.connect("toggled", self._on_preset_toggled, preset)
            self.radio_items[preset] = item
            menu.append(item)

        menu.append(Gtk.SeparatorMenuItem())

        refresh_item = Gtk.MenuItem.new_with_label("Refresh")
        refresh_item.connect("activate", self._on_refresh)
        menu.append(refresh_item)

        quit_item = Gtk.MenuItem.new_with_label("Quit")
        quit_item.connect("activate", self._on_quit)
        menu.append(quit_item)

        menu.show_all()
        return menu

    def _on_preset_toggled(self, item, preset):
        """Handle preset radio item toggle."""
        if not item.get_active():
            return

        if self.current_value == preset:
            return

        success, error_msg = set_threshold(preset)
        if success:
            self.current_value = preset
            self._update_label()
        else:
            self._show_error(f"Failed to set threshold to {preset}%:\n{error_msg}")
            self._refresh_state()

    def _on_refresh(self, _item):
        """Refresh current threshold from sysfs."""
        self._refresh_state()

    def _refresh_state(self):
        """Re-read threshold and update UI."""
        self.current_value = read_current_threshold(self.battery_path)
        self._update_label()
        for preset, item in self.radio_items.items():
            item.handler_block_by_func(self._on_preset_toggled)
            item.set_active(self.current_value == preset)
            item.handler_unblock_by_func(self._on_preset_toggled)

    def _show_error(self, message):
        """Show error dialog."""
        dialog = Gtk.MessageDialog(
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="Battery Limit Error",
        )
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()

    def _on_quit(self, _item):
        Gtk.main_quit()

    def run(self):
        Gtk.main()


def main():
    app = BatteryLimitApp()
    app.run()


if __name__ == "__main__":
    main()

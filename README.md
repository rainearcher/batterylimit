# Battery Limit

System tray app for Linux that toggles the battery charge limit between configurable presets (default: 80% and 100%).

## Requirements

- Linux with `/sys/class/power_supply/BAT0/charge_control_end_threshold` support
- Python 3
- GTK3 + AyatanaAppIndicator3 (pre-installed on Linux Mint)
- PolicyKit (`pkexec`)

## Install

```bash
sudo ./install.sh
```

This will:
- Copy files to `/opt/batterylimit/`
- Install a PolicyKit policy for authenticated threshold changes
- Add an autostart entry so it launches on login
- Start the app immediately

## Uninstall

```bash
sudo ./uninstall.sh
```

## Usage

- The app appears in the system tray with a battery icon and the current charge limit
- Click the icon to see a menu with preset options
- Select a preset to change the charge limit (PolicyKit will prompt for authentication)
- Use **Refresh** to re-read the current threshold from the system

## Configuration

Edit `~/.config/batterylimit/config.json`:

```json
{
  "presets": [80, 100],
  "battery_path": "/sys/class/power_supply/BAT0/charge_control_end_threshold"
}
```

- **presets**: List of charge limit percentages to show in the menu
- **battery_path**: Path to the sysfs charge threshold file

## Running without install

```bash
python3 batterylimit.py
```

Note: Without the PolicyKit policy installed, you'll need to enter your password each time you change the threshold. The helper script path also defaults to `/opt/batterylimit/batterylimit-set.sh`, so for development you may want to modify `HELPER_SCRIPT` in `batterylimit.py`.

# Crackula Community · Setup guide

**One ZIP installs any combination of the 15 Community plugins.** Run it directly with Python. Keep the ZIP intact. The same file can make a smaller ZIP on your PC.

This edition includes the local artwork and selected display, pet and health features. It starts with fresh settings. Read `CONTENTS.md` inside the ZIP for what changed and what stays private. A custom ZIP may contain fewer plugins. Its `--list` output is definitive.

## 1 · Pick your plugins

Select a plugin name for its illustrated guide on GitHub. The guides use demo data. The installer and picker work offline without downloading the images.

| Name for the installer | What you get |
|---|---|
| `pager` | [Paper Pager](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/pager/README.md) · Post local alerts, group repeats and resolve incidents. Keeps 50 items. |
| `faces` | [Face Studio](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/faces/README.md) · Preview 15 themes, remap 25 native expressions and apply them to the screen. |
| `psv` | [PSV history](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/psv/README.md) · Read existing session dates, durations and cycle counts. No scanning or network records. |
| `comic` | [Crypt Comic](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/comic/README.md) · Three local activity panels, a scene editor and PNG download. |
| `drop` | [Dead Drop](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/drop/README.md) · Five temporary notes or UTF-8 text files in the existing web interface. |
| `night_watch` | [Night Watch](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/night_watch/README.md) · Local events, challenges and discussions. No Discord bot. |
| `cartridges` | [Cursed Cartridges](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/cartridges/README.md) · Import, preview, export and load data-only presets. Includes a memory game. |
| `layout` | [Display Layout](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/layout/README.md) · Drag supported widgets or enter pixel coordinates. Separate AUTO, PSV and MANU profiles. |
| `flatline` | [Flatline](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/flatline/README.md) · Backup and restore-test reminders with manually recorded dates. |
| `pet` | [Cyber Tamagotchi](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/pet/README.md) · 17 pets, six rooms, training and levels. Saves in the browser. |
| `ai` | [AUTO / AI Control](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/ai/README.md) · Read-only mode and configuration status. No mode or model changes. |
| `crypt` | [The Crypt](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/crypt/README.md) · Optional dashboard for installed modules. |
| `clock` | [Clock](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/clock/README.md) · Date and time on screen and web. |
| `health` | [Vitals](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/health/README.md) · CPU temperature, memory use, free storage and uptime. |
| `battery` | [PiSugar](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/battery/README.md) · Power and charge from the existing local daemon. |

Each plugin works independently. Include `crypt` if you want a common landing page. Choose `faces,pet` if you only want the artwork and game.

### Optional · Create a smaller ZIP with checkboxes

Open the separate **Crackula-Plugin-Picker.html** file in Chrome or Edge. It contains the full Community payload and works offline. Choose **11 Suite pages** to select the original page list, use **Select all** for the full Community edition, or tick individual modules. Click **Save installer ZIP**. The resulting ZIP is ready to copy to the Pi. Keep the checksum shown on the page to compare after transfer. No Python installation is needed on the PC for this method.

### Optional · Create a smaller ZIP in PowerShell

Open PowerShell in the folder containing `Crackula-Community.zip` and run the following command. Python 3.7 or later is required. If the Python launcher is unavailable, substitute `python` for `py -3`.

```powershell
py -3 .\Crackula-Community.zip --build My-Crackula.zip
```

Enter comma-separated names or numbers and press Enter. Pressing Enter on an empty line cancels. To skip the menu, use a command like this one.

```powershell
py -3 .\Crackula-Community.zip --only faces,pet --build My-Crackula.zip
py -3 .\My-Crackula.zip --list
```

The result contains the installer, documentation, license and **only the selected plugin files and their art**. It refuses to overwrite an existing ZIP. No device, account or network is needed for this step. On Linux or macOS use `python3` and omit `.\`.

## 2 · Prepare the receiving Pi

Use a working Pwnagotchi with a Python custom-plugin loader, a configured `/etc/pwnagotchi/config.toml`, and a web interface you can already access. This package does not set up the operating system, network or web login. Use a private, trusted connection. Keep a separate backup of the receiving Pi before installing.

- Use the Python interpreter for that Pwnagotchi installation. Python 3.11+ includes a TOML reader. Older Python 3.7+ needs `tomli` or `toml` already available. The plugins use the existing Flask and Pwnagotchi packages. Face Studio uses Pillow.
- Web forms use the host’s existing authentication, Flask-WTF and CSRF protection. Use a configured authenticated interface. Writes need access to `/var/lib/crackula-community/pages/`. This folder holds private receiver-side data. It stays outside this package.
- The installer follows `main.custom_plugins` under `/etc/pwnagotchi/`, `/usr/local/share/pwnagotchi/` or `/opt/pwnagotchi/`. An absent or empty setting uses `/usr/local/share/pwnagotchi/custom-plugins`. Review the dry run if your image uses different defaults. Symlinked paths are declined.
- Standard Pwnagotchi plugin APIs are required. The reference build is the customized 1.8.5 installation used to create this edition. Other forks, layouts and service names can differ. See the upstream [plugin loader](https://github.com/jayofelony/pwnagotchi/blob/master/pwnagotchi/plugins/__init__.py), [default settings](https://github.com/jayofelony/pwnagotchi/blob/master/pwnagotchi/defaults.toml) and [web handler](https://github.com/jayofelony/pwnagotchi/blob/master/pwnagotchi/ui/web/handler.py).
- Avoid changing the configuration or switching profiles during installation. Only the active `config.toml` is edited. Profile managers can replace it.
- Face Studio expects the native text face widget. Disable other face renderers before installing `faces` or omit it. If the original clock is enabled, Community Clock starts in web-only mode.

Copy **only your chosen ZIP** to the receiving Pi's home directory using your normal file transfer method, for example SFTP. Leave the private recovery archive and unlock helper on the original PC. For simplicity, name the transferred file `Crackula-Community.zip` even if it is a smaller build.

## 3 · Verify and install

Run the following on the receiving Pi from the directory containing the ZIP. Compare the first command's output with the original checksum supplied separately or printed when you built your custom ZIP. Use a trusted source. The built-in checksums detect damaged payloads. A modified installer could change its own checks.

```sh
sha256sum Crackula-Community.zip
python3 Crackula-Community.zip --verify
python3 Crackula-Community.zip --list
sudo python3 Crackula-Community.zip --all --dry-run
```

Check the destination, selection and file count. Choose **one** installation method.

**Install everything in this ZIP**

```sh
sudo python3 Crackula-Community.zip --all
```

**Install a selection directly on this Pi**

```sh
sudo python3 Crackula-Community.zip --only faces,clock --dry-run
sudo python3 Crackula-Community.zip --only faces,clock
```

**Choose from a menu**

```sh
sudo python3 Crackula-Community.zip
```

Pressing Enter after entering a valid selection installs it. Add `--dry-run` to preview a menu selection. Rerunning the same selection leaves matching files in place. Adding a plugin later keeps all previous selections. Version 1.1 can upgrade the unmodified Community 1.0 modules it recognizes by checksum. Check the upgrade count in the dry run. The installer stops on unknown file changes or explicitly disabled modules. It never replaces the original all-in-one Suite.

## 4 · Activate and check

No service is restarted automatically. On images using the standard systemd unit, restart it when ready. This briefly interrupts the interface.

```sh
sudo systemctl restart pwnagotchi
systemctl is-active pwnagotchi
```

Open **Plugins** in the receiving Pi's usual web interface. Follow `crackula_crypt` or any installed `crackula_*` link. Direct paths use `/plugins/crackula_faces`, `/plugins/crackula_pet` and the other names in the table with the same prefix.

See the original-to-Community path table in `CONTENTS.md`. These plugins do not take over the existing controller’s URLs.

- **Paper Pager and Night Watch** · Post alerts or community entries through the device web interface. Reopen an existing title while it is active to group updates. Resolve or close entries from the history list. Each module retains its last 50 items on this Pi. Other authorized web users can see them.
- **Face Studio** · Select a theme and choose Preview theme. Pick an expression on any card and choose Apply. Changes take effect on the next display refresh. Reset mappings restores the native choices when applied. The web preference takes precedence over the configured default. Identical native text expressions share the first matching image. Default coordinates come from the original widget. Optional integer `x`, `y` and `width` options adjust placement. Display Layout overrides saved coordinates for the current mode.
- **PSV history** · Open `/plugins/crackula_psv#history`. It reads up to 100 existing summaries from `/var/lib/pwnagotchi-passive/survey.json` on this device. Use the date filter and Newer or Older links. No original archive is included. Missing data gives an empty page with an explanation. This viewer does not scan or save new surveys.
- **Crypt Comic** · Use the last three Community actions or choose your own scenes. Select Save PNG to download your strip. Install Face Studio for pixel portraits.
- **Dead Drop** · Enter a note or load a UTF-8 text file up to 4,096 characters. Another browser signed into this same interface can download the text within 15 minutes. Files are delivered as plain text. All authorized users can access the inbox. Keep secrets out. A restart clears the inbox.
- **Cursed Cartridges** · Select a preset or import Community JSON. Only the theme, palette and memory game difficulty are accepted. Use Load cartridge to apply, or export the selection as JSON. With Face Studio installed, loading a cartridge also changes its theme.
- **Display Layout** · Choose the profile to edit, move a box or enter coordinates, then save. AUTO includes the AI display label. Positions take effect on a matching display refresh. Face, name, mode, uptime, status and Community clock widgets appear if available. Restore defaults removes only the selected layout.
- **AUTO / AI Control** · Check the last reported screen mode and configuration flag. This page is read-only. Unknown indicates that the host has not provided the corresponding value.
- **Clock** · Set `display = false` in `[main.plugins.crackula_clock]` for web-only mode. Optional `x` and `y` set the top-left display position in pixels. If widgets overlap, adjust them for your layout and restart.
- **Pet** · Choose a companion, use Train and refresh. Progress should remain in the same browser. Flatline dates use the same local storage model. Devices served at the same browser origin share that storage. Use separate browser profiles if you reuse an address. Private browsing may discard saves.
- **Vitals and PiSugar** · Missing sensors show as unavailable. Vitals keeps up to 60 readings in memory while its page is used. PiSugar makes a read-only query to the loopback daemon on port 8423. Neither module changes power settings.

## Undo or troubleshoot

Preview and then reverse the **latest** successful Community installation on the receiving Pi. Repeat to undo earlier selections in reverse order. No-op runs do not add records.

```sh
sudo python3 Crackula-Community.zip --undo --dry-run
sudo python3 Crackula-Community.zip --undo
sudo systemctl restart pwnagotchi
```

Undo checks the recorded file hashes. It restores the prior config, restores any upgraded Community 1.0 files and removes only files created by that install. Runtime page data remains private on the Pi. Modified files or unrelated config edits stop automatic undo. For manual recovery, compare the numbered private record under `/var/lib/crackula-community/changes/` with your current setup. Keep later settings and remove only the corresponding Community tables and files. If power failed during installation, inspect the latest record and `before.toml` before retrying. Empty directories may remain.

**Keep recovery records private.** They include a copy of the receiving Pi's configuration, which may contain secrets. Undo retains these records on that Pi. To remove browser saves, use Flatline's Clear buttons or clear the device site's storage, which may also clear other web preferences.

If a plugin page does not load, check the plugin is enabled, verify the custom directory and inspect the local service log. Keep logs private. If the TOML reader is missing, use the Python environment already used by the Pwnagotchi service. No dependencies are fetched by the installer.

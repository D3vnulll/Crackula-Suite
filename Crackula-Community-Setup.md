# Crackula Community · Setup guide

**One ZIP installs any combination of the seven Community plugins.** Run it directly with Python. Keep the ZIP intact. The same file can make a smaller ZIP on your PC.

This edition includes the local artwork and selected display, pet and health features. It starts with fresh settings. Read `CONTENTS.md` inside the ZIP for what changed and what stays private. A custom ZIP may contain fewer plugins. Its `--list` output is definitive.

## 1 · Pick your plugins

| Name for the installer | What you get |
|---|---|
| `crypt` | The Crypt dashboard links to the other loaded Community pages. Optional. |
| `faces` | Face Studio with 15 themes, 25 native expressions each and expanded portraits |
| `pet` | Cyber Tamagotchi with 17 pets, training, levels and six rooms |
| `clock` | Local clock and calendar on the screen and web |
| `health` | Vitals with temperature, memory use, free disk space and uptime |
| `battery` | PiSugar status on demand. Requires an existing local PiSugar service for readings. |
| `flatline` | Dates of successful backups and restore tests, entered by hand |

Each plugin works independently. Include `crypt` if you want a common landing page. Choose `faces,pet` if you only want the artwork and game.

### Optional · Create a smaller ZIP with checkboxes

Open the separate **Crackula-Plugin-Picker.html** file in Chrome or Edge. It contains the full Community payload and works offline. Select the plugins you want and click **Save installer ZIP**. The resulting ZIP is ready to copy to the Pi. Keep the checksum shown on the page to compare after transfer. No Python installation is needed on the PC for this method.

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

Pressing Enter after entering a valid selection installs it. Add `--dry-run` to preview a menu selection. Rerunning the same selection leaves matching files in place. Adding a plugin later keeps all previous selections. The installer will stop if existing files differ or a selected plugin is explicitly disabled.

## 4 · Activate and check

No service is restarted automatically. On images using the standard systemd unit, restart it when ready. This briefly interrupts the interface.

```sh
sudo systemctl restart pwnagotchi
systemctl is-active pwnagotchi
```

Open **Plugins** in the receiving Pi's usual web interface. Follow `crackula_crypt` or any installed `crackula_*` link. Direct paths use `/plugins/crackula_faces`, `/plugins/crackula_pet` and the other names in the table with the same prefix.

- **Faces** · Open a card and compare the expanded frames. Previewing a collection changes only the gallery. To use it on the device, change the existing `theme` line inside `[main.plugins.crackula_faces]` in `config.toml` to the value shown by the gallery. Optional integer settings `x`, `y` and `width` adjust placement. The default uses the original face position and up to 126 pixels of width. Restart after edits. Native expressions with identical text share the first matching image.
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

Undo checks the recorded file hashes. It restores the prior config and removes only files created by that install. Modified files or unrelated config edits stop automatic undo. For manual recovery, compare the numbered private record under `/var/lib/crackula-community/changes/` with your current setup. Keep later settings and remove only the corresponding Community tables and files. If power failed during installation, inspect the latest record and `before.toml` before retrying. Empty directories may remain.

**Keep recovery records private.** They include a copy of the receiving Pi's configuration, which may contain secrets. Undo retains these records on that Pi. To remove browser saves, use Flatline's Clear buttons or clear the device site's storage, which may also clear other web preferences.

If a plugin page does not load, check the plugin is enabled, verify the custom directory and inspect the local service log. Keep logs private. If the TOML reader is missing, use the Python environment already used by the Pwnagotchi service. No dependencies are fetched by the installer.

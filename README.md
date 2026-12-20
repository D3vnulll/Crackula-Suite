# Crackula Suite

Seven independent custom plugins for Pwnagotchi. **Community Edition 1.0** includes 15 face themes, a virtual pet and a device health dashboard. Install the set together or choose the plugins you want.

[Setup guide](Crackula-Community-Setup.md) · [What's included](CONTENTS.md) · [Checksums](Crackula-Community.sha256) · [Plugin source](source/payload/)

## Get started

1. Download [Crackula-Community.zip](Crackula-Community.zip) using **Download raw file**. Keep the ZIP intact. GitHub's **Download ZIP** button downloads the entire repository, which has a different layout.
2. To pick plugins on a PC, download [Crackula-Plugin-Picker.html](Crackula-Plugin-Picker.html) with **Download raw file**. Open it locally in Chrome or Edge, check the plugins you want, and choose **Save installer ZIP**. It works offline.
3. Transfer your chosen ZIP to a configured Pwnagotchi. The following commands assume the filename `Crackula-Community.zip`. For a custom ZIP, use its filename and the checksum displayed by the picker.

```sh
sha256sum Crackula-Community.zip
python3 Crackula-Community.zip --verify
python3 Crackula-Community.zip --list
sudo python3 Crackula-Community.zip --all --dry-run
```

Compare the checksum with the [published hashes](Crackula-Community.sha256) or your custom checksum. Check the preview, then install all plugins in the chosen ZIP.

```sh
sudo python3 Crackula-Community.zip --all
```

For a selection from the full ZIP, run `sudo python3 Crackula-Community.zip --only faces,pet` instead. Omitting the flags opens a menu. Restart Pwnagotchi when ready and open **Plugins** in its web interface.

## Plugin catalog

| Selection | Plugin | Features |
|---|---|---|
| `crypt` | [The Crypt](source/payload/crackula_crypt.py) | Links to the active Community plugins |
| `faces` | [Face Studio](source/payload/crackula_faces.py) | 375 native expressions and 750 expanded portraits |
| `pet` | [Cyber Tamagotchi](source/payload/crackula_pet.py) | 17 companions, training, levels and six rooms |
| `clock` | [Clock](source/payload/crackula_clock.py) | Movable date and time widget and web clock |
| `health` | [Vitals](source/payload/crackula_health.py) | CPU temperature, memory, uptime and storage |
| `battery` | [PiSugar](source/payload/crackula_battery.py) | Charge and external power from the local PiSugar service |
| `flatline` | [Flatline](source/payload/crackula_flatline.py) | Backup and restore-test reminders |

## Compatibility and recovery

Requires a configured Python-based Pwnagotchi with custom plugin support. See [requirements, activation and undo](Crackula-Community-Setup.md) before installing. The reference loader was a customized Pwnagotchi 1.8.5 build. Local tests covered all 127 plugin selections, simulated installs and rollback, face rendering and browser pages. Hardware compatibility on other builds remains unverified.

The [installer](source/__main__.py) saves a private configuration snapshot on the receiving device. Keep it private. Pet saves and Flatline dates stay in the browser. Community Edition ships without device credentials, captured data or radio tooling.

The [source directory](source/) mirrors the installer ZIP. See [GPL-3.0](source/COPYING.txt) and the [credits and artwork notes](CONTENTS.md#credits-and-source).

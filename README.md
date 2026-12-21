# Crackula Suite

**Community Edition 1.1** brings 15 independent plugins to Pwnagotchi. Pick a face for each expression, arrange your e-paper display, or turn recent activity into a three-panel comic.

[Plugin guides](#plugin-catalog) · [Installer ZIP](Crackula-Community.zip) · [Offline plugin picker](Crackula-Plugin-Picker.html) · [Setup guide](Crackula-Community-Setup.md) · [Checksums](Crackula-Community.sha256)

![Crypt Comic export showing Crackula waking up, looking toward a noise and going back to sleep](docs/images/crypt-comic.png)

*Made with [Crypt Comic](docs/plugins/comic/README.md) and the Crackula theme in [Face Studio](docs/plugins/faces/README.md).*

## What changed in 1.1

Eight new pages join the original seven plugins. Face Studio now saves expression assignments, and Display Layout remembers separate positions for AUTO, PSV and MANU. The installer can upgrade unmodified Community 1.0 files and undo the upgrade.

Coming from the original Suite? Use the [old-to-new page directory](CONTENTS.md#where-the-suite-pages-moved) to update your bookmarks. The Community edition displays existing PSV session summaries and AUTO / AI status in read-only views. It ships without device credentials, captured data or radio tooling.

## Get started

Choose one download. Open the linked file on GitHub and select **Download raw file**.

| What you want | Download | Next step |
|---|---|---|
| All 15 plugins | [Crackula-Community.zip](Crackula-Community.zip) | Keep the installer zipped. GitHub's **Code → Download ZIP** produces a separate source archive. |
| The 11 original Suite pages or a custom set | [Crackula-Plugin-Picker.html](Crackula-Plugin-Picker.html) | Open locally in Chrome or Edge. Choose **11 Suite pages** or tick individual plugins, then **Save installer ZIP**. Add **The Crypt** for a dashboard. |

Check the [requirements](Crackula-Community-Setup.md) and transfer the installer to your configured Pi. Run these commands on the Pi, substituting your ZIP's filename if you used the picker.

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

To install just Face Studio and Cyber Tamagotchi from the full ZIP, use `sudo python3 Crackula-Community.zip --only faces,pet` instead. Omitting the flags opens a menu.

Restart Pwnagotchi when ready and open **Plugins** in its web interface. If you installed **[The Crypt](docs/plugins/crypt/README.md)**, open `/plugins/crackula_crypt` to see your active plugins.

## Inside the Suite

**[Face Studio](docs/plugins/faces/README.md)** · Choose from 15 themes, map 25 expressions and compare two expanded portraits for each expression.

![Face Studio showing the right glance, left glance and happy right glance with expanded Crackula portraits](docs/images/face-studio.png)

| [Display Layout](docs/plugins/layout/README.md) | [Cyber Tamagotchi](docs/plugins/pet/README.md) |
|---|---|
| ![Display Layout preview showing a selected face widget, clock and position controls in MANU](docs/images/display-layout.png) | ![Level two raven in the Crypt Echo Chapel with the pet training controls](docs/images/cyber-tamagotchi.png) |
| Drag a widget or enter its pixel coordinates. Save the layout for the selected mode. | Raise one of 17 companions. Each pet has its own progress in your browser. |

*Screenshots use a simulated display and a fresh browser save. Actual widget positions depend on the display.*

## Plugin catalog

Choose a plugin name for its illustrated guide, setup notes and Python source. Screenshots use demo data. The selection column gives the name to use with `--only`.

| Selection | Plugin | Features |
|---|---|---|
| `pager` | [Paper Pager](docs/plugins/pager/README.md) | Post local alerts, group repeats and resolve incidents. Keeps 50 items. |
| `faces` | [Face Studio](docs/plugins/faces/README.md) | Preview 15 themes, remap 25 native expressions and apply them to the screen. |
| `psv` | [PSV history](docs/plugins/psv/README.md) | Read existing session dates, durations and cycle counts. No scanning or network records. |
| `comic` | [Crypt Comic](docs/plugins/comic/README.md) | Three local activity panels, a scene editor and PNG download. |
| `drop` | [Dead Drop](docs/plugins/drop/README.md) | Five temporary notes or UTF-8 text files in the existing web interface. |
| `night_watch` | [Night Watch](docs/plugins/night_watch/README.md) | Local events, challenges and discussions. No Discord bot. |
| `cartridges` | [Cursed Cartridges](docs/plugins/cartridges/README.md) | Import, preview, export and load data-only presets. Includes a memory game. |
| `layout` | [Display Layout](docs/plugins/layout/README.md) | Drag supported widgets or enter pixel coordinates. Separate AUTO, PSV and MANU profiles. |
| `flatline` | [Flatline](docs/plugins/flatline/README.md) | Backup and restore-test reminders with manually recorded dates. |
| `pet` | [Cyber Tamagotchi](docs/plugins/pet/README.md) | 17 pets, six rooms, training and levels. Saves in the browser. |
| `ai` | [AUTO / AI Control](docs/plugins/ai/README.md) | Read-only mode and configuration status. No mode or model changes. |
| `crypt` | [The Crypt](docs/plugins/crypt/README.md) | Optional dashboard for installed modules. |
| `clock` | [Clock](docs/plugins/clock/README.md) | Date and time on screen and web. |
| `health` | [Vitals](docs/plugins/health/README.md) | CPU temperature, memory use, free storage and uptime. |
| `battery` | [PiSugar](docs/plugins/battery/README.md) | Power and charge from the existing local daemon. |

## Compatibility and recovery

Requires a configured Python-based Pwnagotchi with custom plugin support. See [requirements, activation and undo](Crackula-Community-Setup.md) before installing. The reference loader was a customized Pwnagotchi 1.8.5 build. Local tests covered all 15 standalone plugins, simulated installs, upgrades and rollback, face rendering and browser pages. Hardware compatibility on other builds remains unverified.

The [installer](source/__main__.py) saves a private configuration snapshot on the receiving device. Keep recovery records and runtime data off GitHub. See the [setup guide](Crackula-Community-Setup.md#undo-or-troubleshoot) for rollback instructions.

The [source directory](source/) mirrors the installer ZIP. See [GPL-3.0](source/COPYING.txt) and the [credits and artwork notes](CONTENTS.md#credits-and-source).

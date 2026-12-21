# Crackula Community 1.1

## Where the Suite pages moved

The Community edition has 15 individually installable plugins. The original pages shared a controller. Each Community page has its own address on the receiving Pi. Old bookmarks still point to the original installation.

Open **Crackula-Plugin-Picker.html** locally and choose **11 Suite pages** to select just these features. Add **The Crypt** for a dashboard or **Select all** for all 15. To inspect the Python files, look in `payload/` inside the ZIP or `source/payload/` in the repository. The final path component before any fragment matches the Python filename without its `.py` extension.

| Page | Original path | Community path | What you get |
|---|---|---|---|
| [Paper Pager](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/pager/README.md) | `/plugins/crackula_suite/pager` | `/plugins/crackula_pager` | Post local alerts, group repeats and resolve incidents. Keeps 50 items. |
| [Face Studio](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/faces/README.md) | `/plugins/crackula_suite/studio` | `/plugins/crackula_faces` | Preview 15 themes, remap 25 native expressions and apply them to the screen. |
| [PSV history](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/psv/README.md) | `/plugins/passive_survey#history` | `/plugins/crackula_psv#history` | Read existing session dates, durations and cycle counts. No scanning or network records. |
| [Crypt Comic](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/comic/README.md) | `/plugins/crackula_suite/comic` | `/plugins/crackula_comic` | Three local activity panels, a scene editor and PNG download. |
| [Dead Drop](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/drop/README.md) | `/plugins/crackula_suite/drop` | `/plugins/crackula_drop` | Five temporary notes or UTF-8 text files in the existing web interface. |
| [Night Watch](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/night_watch/README.md) | `/plugins/crackula_suite/night-watch` | `/plugins/crackula_night_watch` | Local events, challenges and discussions. No Discord bot. |
| [Cursed Cartridges](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/cartridges/README.md) | `/plugins/crackula_suite/cartridges` | `/plugins/crackula_cartridges` | Import, preview, export and load data-only presets. Includes a memory game. |
| [Display Layout](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/layout/README.md) | `/plugins/crackula_suite/layout` | `/plugins/crackula_layout` | Drag supported widgets or enter pixel coordinates. Separate AUTO, PSV and MANU profiles. |
| [Flatline](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/flatline/README.md) | `/plugins/crackula_suite/flatline` | `/plugins/crackula_flatline` | Backup and restore-test reminders with manually recorded dates. |
| [Cyber Tamagotchi](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/pet/README.md) | `/plugins/crackula_suite/tamagotchi` | `/plugins/crackula_pet` | 17 pets, six rooms, training and levels. Saves in the browser. |
| [AUTO / AI Control](https://github.com/D3vnulll/Crackula-Suite/blob/main/docs/plugins/ai/README.md) | `/plugins/crackula_suite/ai` | `/plugins/crackula_ai` | Read-only mode and configuration status. No mode or model changes. |

## Changes in 1.1

The [plugin catalog](https://github.com/D3vnulll/Crackula-Suite#plugin-catalog) now links to 15 illustrated guides. Select a page name above for a walkthrough, examples and troubleshooting. The screenshots use demo data and stay outside the installer.

Paper Pager, PSV history, Crypt Comic, Dead Drop, Night Watch, Cursed Cartridges, Display Layout and the read-only AUTO / AI page join the seven plugins from 1.0. Face Studio can now save its theme and expression mappings on the receiving Pi. The optional dashboard, Clock, Vitals and PiSugar round out the set.

Community actions send only predefined activity types to the optional Face Studio and Crypt Comic modules. Private messages never become captions. The comic uses text expressions when Face Studio is absent. Cartridges use three approved settings and can change the active theme when Face Studio is installed. No original save files are required.

## Privacy and scope

The package contains no source-device configuration, credentials, saved sessions, identifiers, private contact details, service logs, captures, survey history, browser saves, raw state files, backup unlock helper or original recovery archive. New plugin defaults come from the installer. Photos, arbitrary uploads, user-supplied descriptions and profile settings are excluded from artwork selection.

The original all-in-one controller, live survey collection, radio and capture tools, Discord integration, external endpoints, remote administration and system overrides are excluded. The PSV viewer reads only on the receiving device. It displays timing and saved cycle counts. No service is installed, enabled or restarted by the installer. Community pages use the host's existing web access controls and load local resources. Access to the host interface also gives access to these pages.

A custom build reads only approved members inside this ZIP. It does not import files or settings from the machine that builds it. A receiving Pi retains a private config snapshot for each installation. Keep those local records separate from any release.

## Credits and source

Community adaptations of the Crackula Suite face widget, companion progression, Flatline, PiSugar and clock features use GPL-3.0. The original clock credits LoganMD and NeonLightning. Changes include modular packaging, local state, configuration checks, display controls and read-only monitoring. Source is included in this archive, including the installer in `__main__.py`. See `COPYING.txt` for the GNU General Public License, version 3.

Face and companion artwork comes from the owner's local collection. Artwork rights remain with their respective holders. Check redistribution rights before publishing the art or a package that contains it.

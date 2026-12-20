# Crackula Community 1.0

This is a portable selection derived from the local Crackula Suite 1.6.0 backup. The original, device-specific installation remains in the private backup. The Community plugins use separate names, start fresh, and load through the built-in Pwnagotchi plugin interface.

## What changed

| Source feature | Community implementation |
|---|---|
| The Crypt | Dashboard showing only active Community plugins |
| Face Studio | Native face widget and read-only theme gallery. The pack holds 375 allowlisted monochrome grids and 750 expanded portraits. No boot sequence. |
| Cyber Tamagotchi | Browser game with the original level curve, 408 portrait frames and six room backgrounds. No shared identity or device saves. |
| Clock | Date and time with movable display coordinates and web clock |
| Memory and temperature | Read-only Vitals page with recent in-memory samples |
| PiSugar 3 | Battery and external power status from the existing local service |
| Flatline | Browser-local reminders. Enter successful backup and restore-test dates yourself. |

The full Community ZIP contains these seven modules. In a smaller build, `--list` shows the actual selection. No dashboard dependency is required. Each module has its own commented source file under `payload/`. The two artwork bundles are compressed JSON with fixed image data.

## Privacy and scope

The package contains no source-device configuration, credentials, saved sessions, identifiers, private contact details, service logs, captures, survey history, browser saves, raw state files, backup unlock helper or original recovery archive. New plugin defaults come from the installer. Photos, arbitrary uploads, user-supplied descriptions and profile settings are excluded from artwork selection.

The original all-in-one controller, radio and survey features, capture and credential tools, peer and network integrations, Discord, remote administration and system overrides are omitted. No service is installed, enabled or restarted by the installer. Community pages use the host's existing web access controls and load local resources. Access to the host interface also gives access to these pages.

A custom build reads only approved members inside this ZIP. It does not import files or settings from the machine that builds it. A receiving Pi retains a private config snapshot for each installation. Keep those local records separate from any release.

## Credits and source

Community adaptations of the Crackula Suite face widget, companion progression, Flatline, PiSugar and clock features use GPL-3.0. The original clock credits LoganMD and NeonLightning. Changes include modular packaging, browser-local state, configuration checks and read-only monitoring. Source is included in this archive, including the installer in `__main__.py`. See `COPYING.txt` for the GNU General Public License, version 3.

Face and companion artwork comes from the owner's local collection. Artwork rights remain with their respective holders. Check redistribution rights before publishing the art or a package that contains it.

# Vitals

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_health.py)

Use Vitals to check the Pi's temperature, memory use, free storage and uptime. Keep the page visible to compare changes over several minutes.

**Installer selection**  `health`  ·  **Device page**  `/plugins/crackula_health`

![Vitals with four current readings and five rows of one-minute samples from a simulated Pi](../../images/vitals.png)

## Read the cards

| Reading | How to interpret it |
|---|---|
| CPU temperature | The first Linux thermal zone, shown in degrees Celsius to one decimal place. The sensor available at that location depends on the board. |
| Memory used | The share of total memory left after subtracting the kernel's available-memory estimate. Values are rounded to the nearest percent. |
| Disk free | Space available on the root filesystem in GiB. Separate mounted drives have their own capacity. |
| Uptime | Days, hours and minutes since the system started. Restarting just the Pwnagotchi service can clear the table while uptime continues. |

## Follow a change

1. Read **Updated at** to see how recent the sample is.
2. Leave the tab visible. It reloads once per minute. **Refresh** requests the page immediately, but requests within the same 60-second sampling window reuse the current values.
3. Read **Recent readings** from the top down. The first row supplies the cards. In the demo, CPU temperature fell from 43.1 °C at 21:12 to 42.3 °C at 21:14 while disk space stayed at 7.84 GiB.

## Why the table may have gaps

The plugin takes readings when the page is requested. A hidden tab stops its automatic refresh, and missed intervals are never filled in. The plugin keeps the latest 60 samples in memory and discards them on restart. A short table after startup is normal.

**Unavailable** means the host could not read or interpret that specific counter. Other readings can still work. For a power reading, open [PiSugar](../battery/README.md) if the device has PiSugar hardware. To check the time used for the table, see [Clock](../clock/README.md).

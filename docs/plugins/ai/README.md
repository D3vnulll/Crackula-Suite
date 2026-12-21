# AUTO / AI Control

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_ai.py)

Read the mode last shown on the screen alongside the AI setting last reported by the host. The Community page is a status view. It has no switches, model controls or service actions.

**Installer selection**  `ai`  ·  **Device page**  `/plugins/crackula_ai`

![AUTO and AI status page showing MANU on the display and a Disabled configuration flag](../../images/mode-status.png)

*This simulated device reported MANU on its last screen update and a disabled AI setting in its last configuration update.*

## Understand the two cards

| Card | Possible values | Where the value comes from |
|---|---|---|
| Display mode | `MANU`, `PSV`, `AUTO`, `AI` or **Unknown** | The most recent recognized mode label from the display |
| Configured AI flag | **Enabled**, **Disabled** or **Unknown** | A true or false value in the last AI configuration the host provided |

The host updates these values separately. For example, an enabled setting can appear while the display still reads MANU. The flag alone does not establish that a model is running or that the device recently changed modes.

## Check a reading

1. Compare **Display mode** with the label on the device.
2. Wait for the next screen refresh and choose **Refresh status**. This reloads the two values the plugin already received.
3. Treat **Unknown** as missing information. After startup, either card can remain unknown until the host sends the corresponding update. An unsupported mode label or a non-boolean flag also produces **Unknown**.

If you are checking widget placement, [Display Layout](../layout/README.md) uses the AUTO position profile for both AUTO and AI. This status page preserves the original label so you can tell them apart.

## What persists

The plugin keeps only the last mode and flag in memory. Restarting it clears those readings. There is no timeline of mode changes or copy of the full configuration. For existing session dates and totals, see [PSV history](../psv/README.md).

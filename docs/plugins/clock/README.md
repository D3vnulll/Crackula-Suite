# Clock

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_clock.py)

Check the Pi's local time and UTC offset in a browser, or put a two-line clock on the e-paper display. The date sits above the time.

**Installer selection**  `clock`  ·  **Device page**  `/plugins/crackula_clock`

![Clock showing a sample Saturday date, 21:14:08, UTC offset +0000 and Display on](../../images/clock.png)

## Read the time

The web page starts with the Pi's date and 24-hour time, including seconds. It advances locally in the browser and reloads at midnight. Refresh the page to pick up a clock correction or time-zone change on the Pi.

**Display on** means the plugin attached its two screen widgets. The device shows a short date such as `31 Oct` and a time such as `21:14` on screen refreshes. The web page remains available with **Display off**.

## Place the two lines

The installer normally enables the widget. If it finds the original clock already enabled, it starts Community Clock in web-only mode to prevent duplicate lines.

The default left edge is the screen width minus 52 pixels. The top is the screen height minus 32 pixels. On a 250 × 122 display, the two lines start at the following positions.

| Widget | Example X | Example Y |
|---|---|---|
| `cc_date` | 198 | 90 |
| `cc_time` | 198 | 99 |

Use [Display Layout](../layout/README.md) to move those widgets separately for each display profile. For a common starting position, edit the existing `[main.plugins.crackula_clock]` section on the Pi. Keep its existing `enabled` setting and adjust the individual options below.

| Option | Effect |
|---|---|
| `display = false` | Show the clock only in the browser. Set it to `true` for the screen as well. |
| `x` and `y` | Nonnegative pixel coordinates for the date. Time starts nine pixels lower. |

After a configuration change, restart the host when convenient. If a widget is missing, check that the chosen origin leaves at least 48 × 18 pixels on screen. If a saved profile overrides the position, review that profile before changing coordinates again.

The clock reads the device's time. It does not set the time zone or synchronize the system clock.

# PiSugar

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_battery.py)

Check a PiSugar battery from the Pwnagotchi web interface. The page shows the remaining charge, whether external power is connected and whether the battery controller allows charging.

**Installer selection**  `battery`  ·  **Device page**  `/plugins/crackula_battery`

![PiSugar demo with 78 percent battery, external power connected and charging paused](../../images/pisugar.png)

## Read the three signals

| Field | What it tells you |
|---|---|
| Battery | The percentage reported by PiSugar, rounded to the nearest whole number. The bar uses the same value. |
| External power | Whether the controller detects an external power source. |
| Charging | Whether the controller currently permits charging. This is a permission flag. It cannot tell you the current flowing into the battery. |

In the example above, the pack has external power and charging is paused. These readings can coexist. This page does not change charge limits, turn charging on or off, or shut down the Pi.

## Recognize the low-battery message

![PiSugar demo with 12 percent battery, external power disconnected, charging allowed and Low battery displayed](../../images/pisugar-low.png)

**Low battery** appears when the displayed level is 15% or lower **and** external power is disconnected. In this second example, charging is allowed but the controller sees no external power. The message appears on the web page only.

## Refresh or troubleshoot

1. The device needs PiSugar hardware and a compatible local PiSugar service. The Community installer supplies only the viewer.
2. Choose **Refresh reading**. The plugin caches the result in ten-second intervals, so two quick requests can show the same reading. There is no continuous polling from the e-paper screen.
3. If you see **Reading unavailable**, check that the existing daemon is running locally on the Pi and supports all three fields. The viewer expects the local service on port 8423. A timeout, missing field or invalid value makes the entire reading unavailable.

There is no battery history file. For temperature, free disk space and uptime, see [Vitals](../health/README.md).

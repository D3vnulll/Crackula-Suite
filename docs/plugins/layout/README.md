# Display Layout

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_layout.py)

Arrange the face, clock and text widgets on the Pi's display. Store separate positions for MANU, PSV and AUTO so each mode can use the space differently.

**Installer selection**  `layout`  ·  **Device page**  `/plugins/crackula_layout`

![Display Layout on a simulated 250 by 122 screen with the face selected at X zero and Y sixteen, plus separate date and time boxes](../../images/display-layout.png)

*Blue boxes mark native widgets. The peach boxes are the Community clock. The outlined box is selected. The preview shows widget names and estimated sizes, keeping actual display text off the web page.*

## Move a widget

1. Check **Active display** for the current mode and screen dimensions. Choose the **AUTO**, **PSV** or **MANU** profile you want to edit. The AI display label uses the AUTO profile.
2. Drag a box or select a widget from the menu. For precise placement, enter whole pixels in **X** and **Y**. The top-left pixel is `0, 0`. X increases to the right and Y increases downward.
3. To match the example, choose **MANU**, select **face** and set X to 0 and Y to 16. Leave space for the name below and the status text to the right.
4. Choose **Save MANU** before switching profiles. The button follows the chosen profile. Positions appear on the next refresh in the matching mode. Choosing a profile in the editor leaves the device mode unchanged.

## Plan space on the display

| Box | Estimated width × height in pixels |
|---|---|
| `face` | 122 × 42 |
| `name` | 72 × 10 |
| `status` | 120 × 39 |
| `mode` | 25 × 11 |
| `uptime` | 65 × 11 |
| `cc_date` and `cc_time` | 46 × 9 each |

Only detected widgets with usable positions appear. [Clock](../clock/README.md) must have its screen display enabled for the two clock boxes. [Face Studio](../faces/README.md) can draw up to 126 pixels wide, so leave a few extra pixels beside its box. The editor limits coordinates to the estimated bounds but allows boxes to overlap.

## Restore a profile

**Restore defaults** removes the saved positions for the selected profile only. Other profiles remain in `/var/lib/crackula-community/pages/layout.json`. The plugin keeps the original widget coordinates and restores them when unloaded.

If a save fails after a display change, reload the page to discover the current widgets and try again. A save needs the same set of widgets that the Pi sees at submission time.

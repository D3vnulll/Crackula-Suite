# The Crypt

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_crypt.py)

Bookmark The Crypt to open the Community plugins currently running on your Pi. The dashboard builds its list whenever you visit, so a custom installation gets a smaller set of cards.

**Installer selection**  `crypt`  ·  **Device page**  `/plugins/crackula_crypt`

![A custom dashboard with three numbered cards for Face Studio, Crypt Comic and Display Layout](../../images/crypt-small.png)

*This example uses four selections. The Crypt provides the page, and the three other plugins provide the cards.*

## Find a plugin

1. Open **Plugins** in the Pwnagotchi web interface and select **crackula_crypt**.
2. Choose a card by name or use its description to find a task. The entire card opens the plugin on the same device.
3. Use **The Crypt** in the Community navigation to return. The **CRACKULA** link opens the host's full plugin list.

Card numbers follow the current list. If the selection changes, a number can refer to a different plugin. Bookmark the plugin's own device path for a permanent shortcut.

## Choose a dashboard

| What you want | Installer selections | What appears |
|---|---|---|
| Design a display | `crypt,faces,comic,layout` | [Face Studio](../faces/README.md), [Crypt Comic](../comic/README.md) and [Display Layout](../layout/README.md) |
| Check device status | `crypt,clock,health,battery` | [Clock](../clock/README.md), [Vitals](../health/README.md) and [PiSugar](../battery/README.md) |
| Coordinate a meetup | `crypt,night_watch,pager,drop` | [Night Watch](../night_watch/README.md), [Paper Pager](../pager/README.md) and [Dead Drop](../drop/README.md) |

The dashboard is optional. Every plugin also opens directly through the host's **Plugins** page.

## Full installation

![The Crypt with all 14 other Community modules loaded, from Paper Pager to PiSugar](../../images/the-crypt.png)

With all 15 selections loaded, the dashboard shows 14 cards because it omits itself. It reads the host's loaded plugin list and keeps no separate list of favorites or installation settings.

**No companions loaded** means The Crypt cannot see any other active Community plugins. Verify the selection in your installer, confirm the relevant plugin is enabled and reload the page after the host has restarted. A file on disk alone does not produce a card.

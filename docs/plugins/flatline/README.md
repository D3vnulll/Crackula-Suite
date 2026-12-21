# Flatline

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_flatline.py)

Keep two dates side by side so you can tell how recently you made a backup and how recently you proved you could restore one. You record each result yourself.

**Installer selection**  `flatline`  ·  **Device page**  `/plugins/crackula_flatline`

![Flatline with a sample backup three days ago and a successful restore test fourteen days ago](../../images/flatline.png)

*In the demo the backup is newer than the last restore test. Recording the backup leaves the test date unchanged.*

## Record a successful operation

1. Complete your backup or restore test using your usual process. Flatline only records dates. It cannot create a backup, inspect an archive or verify a restore.
2. Use **Last successful backup** for a completed backup. Use **Last successful restore test** after confirming a restore worked.
3. Choose **Today** on the appropriate card, or select an earlier **Completed on** date. The age changes immediately. Future dates are unavailable.
4. Reload the page and check that both dates remain. There is no separate Save button.

## Interpret the cards

| Display | Meaning |
|---|---|
| Unrecorded | No date is saved for this card in the current browser. |
| Today | The recorded date matches the browser's local calendar date. |
| 1 day ago | The recorded date was yesterday, even if fewer than 24 hours have elapsed. |
| 14 days ago | Fourteen calendar dates have passed since the saved date. |

Flatline uses the browser calendar at page load. If the tab has been open overnight, refresh it. The Pi's own date is available separately in [Clock](../clock/README.md).

## Correct or clear a date

Choose the correct date to replace the previous value. **Clear** removes only the date on that card. Each card stores one date, with no history of earlier entries.

Dates stay in local site storage for this browser profile. A different browser or address can show **Unrecorded**. If multiple devices use the same address, separate profiles keep their dates apart. **Storage unavailable** means changes will last for the current page only. Use the individual **Clear** buttons to preserve other site data such as [Cyber Tamagotchi](../pet/README.md) progress.

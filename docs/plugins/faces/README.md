# Face Studio

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_faces.py)

Choose a visual theme and assign a portrait to each of 25 native expressions. The web gallery works on its own. For the e-paper display, Face Studio needs Pillow and the host's original text face widget.

**Installer selection**  `faces`  ·  **Device page**  `/plugins/crackula_faces`

![Crackula theme with LOOK R mapped to the happy right glance, while LOOK L keeps its original portrait](../../images/face-mapping.png)

*The card title names the incoming expression. The menu below the image selects the portrait that will appear. In this example, a normal right glance gets a smile.*

## Change one expression

1. Choose one of the 15 themes and select **Preview theme**. The gallery changes while the display keeps its saved theme. Preview a theme before editing its cards, because previewing reloads the page.
2. Find **LOOK R** and select **look r happy** beneath it. Compare the small image with the **LOOK R HAPPY** card.
3. Choose **Apply** followed by the theme name. The Pi saves the theme and assignments for the next screen refresh. Reload the page to confirm the selection.
4. To undo a single mapping, select the expression named on its card and apply again. **Reset mappings** restores every selector to its own expression. Choose **Apply** to save that reset.

![Three default glance cards expanded to show two detailed illustrations beneath each display portrait](../../images/face-studio.png)

**Expanded portraits** opens two larger illustrations for comparison. The small monochrome preview is the image used for the screen. Changing a selector updates the small preview, while the expanded gallery still belongs to the original card.

## Which activities trigger a face?

A Community action can temporarily take priority over a native expression for 15 seconds. The display has to refresh within that window. The newest action takes precedence, and your mappings also apply to these temporary expressions.

| Community action | Default expression |
|---|---|
| Post a Paper Pager alert | `intense` |
| Post a Night Watch update | `look_r_happy` |
| Resolve an alert or close a Night Watch item | `happy` |
| Leave a Dead Drop note | `excited` |
| Save or reset a display layout | `smart` |
| Load a cartridge | `cool` |
| Apply a Face Studio theme or mapping | `grateful` |

Only the activity type passes between plugins. [Crypt Comic](../comic/README.md) uses the saved theme and mapped portraits as well.

## Display and storage

- **Gallery only** means the plugin did not attach to a native `Text` face widget. Check for another face renderer. Unrecognized face text falls back to the original widget. If two native expressions share identical text, the first match wins.
- The Pi saves preferences in `/var/lib/crackula-community/pages/faces.json`. A saved theme takes priority over the configured default. Loading a preset in [Cursed Cartridges](../cartridges/README.md) can change the theme while retaining your assignments.
- The default portrait is 126 × 42 pixels. Optional integer `x`, `y` and `width` settings adjust its position and size. If fewer than 36 pixels of usable width remain, the native face is used. A matching [Display Layout](../layout/README.md) profile takes priority over the configured position.

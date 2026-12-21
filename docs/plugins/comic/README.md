# Crypt Comic

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_comic.py)

Build a three-panel strip from recent Community actions or pick each scene yourself. Save the finished strip as a PNG straight from the browser.

**Installer selection**  `comic`  ·  **Device page**  `/plugins/crackula_comic`

![Crypt Comic editor showing The bell rings, A letter arrives and Back from the dead with a scene selector below each panel](../../images/comic-editor.png)

## Make a strip

1. Open the editor and look at the three panels from left to right. The oldest of the three events is on the left.
2. Use **Panel 1**, **Panel 2** and **Panel 3** to change individual scenes. To recreate the example, select **The bell rings!**, **A letter arrives.** and **Back from the dead.**
3. Choose **Save PNG** once the preview finishes drawing. The browser downloads `crypt-comic.png` at 1080 × 300 pixels. Only the artwork and captions appear in the export.
4. Choose **Latest events** to reload the plugin's current strip. Save any remix you want to keep first. Manual selections last only on the current page.

## Where the story comes from

The plugin starts with three scenes. Each supported action replaces the oldest panel. The Pi keeps the last three activity types in memory and restores the starter story when the plugin restarts.

![Exported starter comic in which Crackula wakes up, hears a noise and goes back to sleep](../../images/crypt-comic.png)

| Action | Caption |
|---|---|
| Post an alert in [Paper Pager](../pager/README.md) | The bell rings! |
| Post a [Night Watch](../night_watch/README.md) update | The watch begins. |
| Resolve an alert or close an update | Back from the dead. |
| Leave a note in [Dead Drop](../drop/README.md) | A letter arrives. |
| Save or reset [Display Layout](../layout/README.md) | Moving day. |
| Load a preset in [Cursed Cartridges](../cartridges/README.md) | A new world opens. |
| Apply a theme or mapping in [Face Studio](../faces/README.md) | A fresh disguise. |

Captions come from a fixed list. Alert titles, messages and note contents never become dialogue. You can choose any of the ten scenes manually even when the companion plugins are absent.

## If you see text faces

The standalone editor uses text expressions. Load Face Studio for pixel portraits, then choose **Latest events** to pick up its active theme and assignments. A portrait that cannot load also falls back to a text face. The download still works.

# Cursed Cartridges

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_cartridges.py)

Bundle a face theme, a game color and a memory challenge into one small preset. Try the settings in Echo chamber before saving them on the Pi or sharing them as JSON.

**Installer selection**  `cartridges`  ·  **Device page**  `/plugins/crackula_cartridges`

![Cosmic explorer selected with a violet four-symbol memory preview, while the saved cartridge is still Crackula with three symbols](../../images/cursed-cartridges.png)

*The selectors show the preview. The Active line shows what the Pi last saved. Here they differ because the preview has yet to be loaded.*

## Try a cartridge

| Built-in preset | Face theme | Game palette | Symbols |
|---|---|---|---|
| Midnight crypt | Crackula | Ember | 3 |
| Cosmic explorer | Cosmic | Violet | 4 |
| Forest familiar | Forest Familiar | Mint | 5 |

1. Choose a cartridge, then adjust **Face theme**, **Game palette** or **Symbols to remember**. Choose **Active cartridge** to return to the saved settings.
2. In **Echo chamber**, choose **Start**. The sequence appears for 2.4 seconds. Wait for **Your turn**, then press the numbered buttons in order. A number can repeat.
3. A correct sequence ends with **Perfect recall!** A mismatch ends the round with **Try again**. Changing the preview resets the game.
4. Choose **Load cartridge** to save the settings in `cartridges.json` on the Pi. The palette colors the game buttons. It leaves the rest of the web interface unchanged.

## Exchange a preset

**Export JSON** downloads the current selection as `cartridge.json`, even if you have yet to load it. The file picker imports a preview. Choose **Load cartridge** only after reviewing the values.

```json
{
  "theme": "cosmic",
  "palette": "violet",
  "difficulty": 4
}
```

An import must be at most 2,048 bytes and contain exactly these three fields. Use a theme identifier from an exported preset, one of `ember`, `mint` or `violet`, and a whole number from 2 through 7. Extra properties or a quoted difficulty cause **Invalid cartridge**.

## Keep your current face

When [Face Studio](../faces/README.md) is loaded, **Use display theme** copies its current theme into the preview. Loading the cartridge then applies the selected theme to Face Studio and retains its expression mappings. Without Face Studio, game settings still work and the exported file retains the theme for another device.

# Cyber Tamagotchi

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_pet.py)

Raise any of 17 companions, earn experience and unlock six rooms. Each companion has its own food, energy, joy, experience and room choice in your browser.

**Installer selection**  `pet`  ·  **Device page**  `/plugins/crackula_pet`

![Level two raven in Crypt Echo Chapel with the four care buttons and eight experience points toward the next level](../../images/cyber-tamagotchi.png)

## Reach level two

1. Choose a new companion from the menu above the portrait. A fresh pet starts with 75 food, 85 energy, 65 joy and 0 XP.
2. Choose **Train** four times. Each session earns 25 XP, so the fourth session reaches level two and unlocks another room.
3. Choose **Feed**, then **Rest**. For a fresh pet playing without a long pause, this brings food to 62 and energy to 63. The top image shows this point in the example with Raven.
4. Open **Room** to choose an unlocked background. A locked room shows the level you need. Switching companions brings back the other pet's progress.

![Raven just after four training sessions, showing the Level up message and zero of 125 XP toward level three](../../images/pet-level-up.png)

*The XP bar starts again at the next level. The first level costs 100 XP, the next costs 125 and each later level needs 25 more than the last.*

## Choose an action

| Action | Food | Energy | Joy | XP |
|---|---:|---:|---:|---:|
| Feed | +35 | 0 | +3 | +4 |
| Play | −6 | −8 | +24 | +12 |
| Rest | 0 | +38 | 0 | +4 |
| Train | −12 | −15 | +6 | +25 |

Food, energy and joy stay between 0 and 100. **Play** and **Train** become unavailable if the pet lacks food or energy. A full meter disables its corresponding **Feed** or **Rest** button. For each whole hour elapsed, the pet loses two food and one joy and recovers one energy.

## Keep your save

Look for **Saved on this browser**. Return with the same browser profile and device address. Two devices accessed at the same web address can share storage in that profile. Use separate browser profiles if you reuse an address.

**Storage unavailable** means the game can keep progress only while this page stays open. Clearing the site's data resets all pets and can also remove [Flatline](../flatline/README.md) dates. The Pi does not hold a backup of browser saves.

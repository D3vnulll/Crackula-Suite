# Dead Drop

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_drop.py)

Move a short piece of plain text between two browsers signed into the same Pi. A drop lasts for up to 15 minutes, and you can remove it sooner.

**Installer selection**  `drop`  ·  **Device page**  `/plugins/crackula_drop`

![Dead Drop with a text form, one sample display note, a countdown and the Download text link](../../images/dead-drop.png)

**Everyone with access to this web interface can read, download or remove a drop.** Use it for ordinary notes like the display test shown here. Keep passwords, private configuration and personal information out of the inbox.

## Send a note

1. Type directly into **Leave a note**, or choose a UTF-8 `.txt` file. The browser reads the file into the text box so you can review or edit the contents.
2. Check the text, then choose **Leave drop**. The new note appears at the top of **Inbox** with its own countdown.
3. On the other browser, open the same device page and refresh it. Read the note or choose **Download text** to save it as `drop.txt`.
4. Choose **Remove** to clear that note from the shared inbox. Downloading leaves the original available until removal or expiry.

## Limits and troubleshooting

| What you see | What to check |
|---|---|
| File rejected | Use a UTF-8 `.txt` file of at most 16 KiB, with up to 4,096 characters and no null bytes. The browser counts UTF-16 units, so some symbols use two. |
| Empty note rejected | Leading and trailing whitespace is stripped. Include visible text. |
| No form at the top | All five slots are full. Wait for a countdown to finish or remove a note you no longer need. |
| A download link no longer works | Refresh the inbox. The note may have expired, been removed or disappeared during a service restart. |

The Pi holds notes in memory. Restarting the plugin clears its inbox. Expiration cannot erase copies already downloaded or read. Use [Paper Pager](../pager/README.md) for a longer-lived status update. Leaving a drop can trigger a letter scene in [Crypt Comic](../comic/README.md) without including the text.

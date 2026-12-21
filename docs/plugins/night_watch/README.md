# Night Watch

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_night_watch.py)

Use Night Watch as a shared bulletin board on one Pwnagotchi. Post a meetup, set a creative challenge or keep an open question visible to everyone who uses the device interface.

**Installer selection**  `night_watch`  ·  **Device page**  `/plugins/crackula_night_watch`

![Night Watch board with an open three-panel comic challenge and a closed theme showcase](../../images/night-watch.png)

*In this demo, three updates belong to one challenge. The earlier showcase is closed.*

## Pick a category

| Category | Example | When to close it |
|---|---|---|
| Event | Theme showcase on Friday | The event has ended |
| Challenge | Make a comic with a surprise ending | Submissions have closed |
| Discussion | Which clock position is easiest to read? | The group has picked a layout |

1. Select the category. Add a title of up to 72 characters and a message of up to 320 characters.
2. Choose **Post update**. The newest update appears first, with the Pi's local date and time.
3. To revise an open item, post the same title again. Letter case does not matter. The latest message and category replace the previous ones, and the report count increases. Use a distinct title for a separate topic.
4. Choose **Close** when the item is complete. Reusing the title after that creates a fresh card.

## Run a small challenge

Try the demo challenge with [Crypt Comic](../comic/README.md). Ask participants to export a three-panel strip and bring it to the meetup. You can revise the deadline by posting the same challenge title with a complete replacement message. The board keeps only the latest wording, so include the original rules if they still apply.

## Where posts go

Night Watch keeps the latest 50 cards in `night_watch.json` in the Pi's Community pages folder. It has no Discord connection, private replies or image attachments. Use [Paper Pager](../pager/README.md) for incidents that need a severity label.

If a second browser shows old posts, refresh the page and check that both browsers are signed into the same Pi. A missing older message may have been replaced by a newer report under the same title.

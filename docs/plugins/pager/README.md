# Paper Pager

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_pager.py)

Keep a shared list of issues on the Pi. Paper Pager groups repeat reports under one title so you can see which issues still need attention.

**Installer selection**  `pager`  ·  **Device page**  `/plugins/crackula_pager`

![Paper Pager with one warning reported twice and a resolved display test](../../images/paper-pager.png)

*Two reports about the spare battery count as one open issue. The display test stays in history after resolution. Both entries are examples.*

## Report an issue

1. Choose **Info**, **Warning** or **Critical**. The category labels the report. It does not send an external notification.
2. Enter a short title, up to 72 characters, and a message, up to 320 characters. Both fields are required.
3. Choose **Post alert**. Look under **History** for the category, device timestamp, report count and current message.

## Update or resolve it

| Action | Result |
|---|---|
| Post the same open title again | The report count increases and the card moves to the top. Capitalization does not matter. |
| Change the message or category but keep the title | The latest report replaces the previous text and category. Include any details you still need. |
| Choose **Resolve** | The card shows **Resolved · Back from the dead**. The open count drops. |
| Reuse a resolved title | A separate issue starts at one report. |

For a useful handoff, keep the title stable and put the changing detail in the message. For example, use *Charge the spare battery* as the title and update the percentage in the message.

## Visibility and history

The Pi stores up to 50 cards in `pager.json` under `/var/lib/crackula-community/pages/`. A long-running issue can fall out of history if enough newer cards arrive. Anyone with access to this web interface can see the reports.

Posting and resolving send only the activity type to [Face Studio](../faces/README.md) and [Crypt Comic](../comic/README.md) when loaded. If a post fails, reopen the page to renew the form and check the host's session protection and write access to the pages folder.

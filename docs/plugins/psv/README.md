# PSV history

[← Plugin catalog](../../../README.md#plugin-catalog) · [Setup and recovery](../../../Crackula-Community-Setup.md) · [Python source](../../../source/payload/crackula_psv.py)

Review the dates, durations and cycle counts of existing sessions on the receiving Pi. This read-only viewer needs an existing local summary archive. It cannot start a survey, record a session or change the archive.

**Installer selection**  `psv`  ·  **Device page**  `/plugins/crackula_psv#history`

![PSV history with five completed sessions across three dates and a separate latest checkpoint](../../images/psv-history.png)

*The examples use fictional dates and totals. No session archive ships with the plugin.*

## Read the history

**Latest checkpoint** appears when the archive has an active entry. It shows the recorded start and cycle count separately. It can remain visible when you filter completed sessions.

| Column | Meaning |
|---|---|
| Date and Start | Session start in the Pi's local time. Check [Clock](../clock/README.md) if a date looks unexpected. |
| Duration | Whole minutes between start and end. A dash means the end time is missing, inconsistent or marked as interrupted. A short completed session can show 0 min. |
| Cycles | The saved count for that session. It does not measure the number of devices or networks. |

## Look up a day

1. Open **All dates** and pick a day from the available history.
2. Choose **Filter**. The completed count now reflects the matching rows. In this example, October 31 has two completed entries.
3. Use **Older** or **Newer** when more than 20 rows match. Choose **All dates** and **Filter** again to return to the full list.

![The date filter set to October 31 with two completed sessions and an unchanged checkpoint](../../images/psv-filtered.png)

## Missing history

The viewer reads `/var/lib/pwnagotchi-passive/survey.json` on each page request. It combines saved entries with the same start time, separates the active entry and keeps the newest 100 completed summaries **before** filtering. An older day can therefore be missing from the list even when the file contains it.

- **No local survey archive found** means the expected file is absent.
- **No completed sessions yet** means there are no usable completed entries. A checkpoint alone can still appear.
- **Cannot read this archive** can indicate invalid data, a file larger than 2 MiB, insufficient read access or a symbolic link.

Only the timing and totals appear here. Keep the underlying file private.

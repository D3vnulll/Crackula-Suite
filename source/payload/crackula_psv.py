"""Display timing and numeric totals from an existing, local PSV summary archive."""
from datetime import datetime
import json
from pathlib import Path
import math
# Shared page template embedded at build time so each plugin works independently.
from flask import Response, render_template_string
import pwnagotchi.plugins as plugins

NAV = dict(crypt="The Crypt", pager="Paper Pager", faces="Face Studio",
           psv="PSV history", comic="Crypt Comic", drop="Dead Drop", night_watch="Night Watch",
           cartridges="Cursed Cartridges", layout="Display Layout", flatline="Flatline",
           pet="Cyber Tamagotchi", ai="AUTO / AI Control", clock="Clock", health="Vitals", battery="PiSugar")
SHELL = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} · Crackula</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#100e18;color:#faf6ed;font:16px/1.53 system-ui,sans-serif}
main,header{width:min(980px,92%);margin:auto}header,.row,nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{padding:24px 0 15px;border-bottom:1px solid #49425b;justify-content:space-between}
.brand{font:900 19px monospace;letter-spacing:3px;color:#ff8a7f}nav{gap:4px}a{color:#ebc7ff;text-decoration:none}
nav a,.tag{font:600 13px monospace;padding:7px 10px;border-radius:6px;color:#c3b9d1}
nav a:hover,a.panel:hover{background:#332642}nav a[aria-current]{background:#563651;color:#ffded1}
h1,h2,p{margin:0 0 12px}h1{font-size:clamp(34px,6vw,52px);line-height:1.04;letter-spacing:-.045em}
h2{font-size:21px;letter-spacing:-.02em}h3{margin:0 0 8px}p,small,footer{color:#c3bacf}
main{padding:36px 0}footer{margin-top:42px;font-size:13px;border-top:1px solid #352e41;padding-top:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(255px,100%),1fr));gap:14px;margin:18px 0}
.panel{display:block;padding:20px;border:1px solid #43374f;border-radius:14px;background:#1e192a;min-width:0}
big{font:700 clamp(24px,4vw,36px) monospace;color:#b1efd2;display:block;margin:10px 0}
label,.label{font:600 14px monospace;color:#f4cba3;display:block;margin-bottom:8px}
button,input,select{font:inherit;padding:9px 13px;border:1px solid #625476;background:#2c243e;border-radius:8px;color:#fff;max-width:100%}
button,select{cursor:pointer}button{background:#ff9588;color:#210e20;border-color:transparent;font-weight:700}
button:hover{background:#ffc796}button:disabled{opacity:.5;cursor:default}code,pre{color:#b1efd2;white-space:pre-wrap;overflow-wrap:anywhere}
progress{width:100%;accent-color:#e8a4ff}img{image-rendering:pixelated;max-width:100%;display:block}
textarea{width:100%;border:1px solid #625476;background:#2c243e;border-radius:8px;color:#fff;padding:10px;font:inherit}
.panel+.panel:not(.grid > *){margin-top:14px}.panel{overflow-wrap:anywhere}button.secondary{color:#edd8ff;background:#40334e}
.notice{color:#b1efd2;margin:14px 0}.notice:empty{display:none}.row>*{min-width:0}nav{max-width:100%}
.art{padding:12px;background:#efe8d7;border-radius:9px;margin:10px 0 14px}
.art img{mix-blend-mode:multiply;margin:auto}strong{color:#fff}summary{cursor:pointer;color:#ecd1fa}
table{width:100%;text-align:left;font:14px/2 monospace}td{border-top:1px solid #493e56}
@media(max-width:520px){header{padding-top:16px}nav a{font-size:12px;padding:7px}main{padding-top:24px}.panel{padding:14px}}
</style></head>
<body><header><a class="brand" href="/plugins">CRACKULA</a>
<nav>{% for key,name in links %}<a href="/plugins/crackula_{{ key }}"{% if name==title %} aria-current="page"{% endif %}>{{ name }}</a>{% endfor %}</nav></header>
<main><h1>{{ title }}</h1>"""
END = """<footer>Crackula Community 1.1 &nbsp; / &nbsp; <a href="/plugins">All Pwnagotchi plugins</a></footer>
</main></body></html>"""


def page(key, template, **data):
    # Only link to loaded modules. Never serialize plugin options or the host config.
    enabled = getattr(plugins, "loaded", {})
    links = [(k, v) for k, v in NAV.items() if k == key or enabled.get("crackula_" + k) is not None]
    html = render_template_string(SHELL + template + END, title=NAV[key], links=links, **data)
    return Response(html, headers={
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; form-action 'self'; base-uri 'none'; frame-ancestors 'self'"
    }, mimetype="text/html")


ARCHIVE = Path("/var/lib/pwnagotchi-passive/survey.json")


def project(record):
    # Return only timestamps, durations and a count of saved survey cycles.
    # No identifiers, client/AP inventories, channels, raw events or locations.
    if not isinstance(record, dict):
        return None
    try:
        start = float(record["started_at"])
        if not math.isfinite(start) or start <= 0:
            return None
        dt = datetime.fromtimestamp(start)
        end = float(record.get("ended_at") or 0)
        if record.get("end_reason") == "interrupted or mode changed":
            end = 0  # Old records used the following boot time here.
        duration = str(int((end-start)/60)) + " min" if start <= end and math.isfinite(end) else "—"
        cycles = min(10 ** 9, max(0, int(record.get("scans", 0))))
        return start, dt.strftime("%Y-%m-%d"), dt.strftime("%H:%M:%S"), duration, cycles
    except (KeyError, ValueError, TypeError, OverflowError, OSError):
        return None


def history():
    if not ARCHIVE.exists():
        return [], None, "No local survey archive found. This viewer needs an existing PSV archive."
    try:
        if ARCHIVE.is_symlink() or not ARCHIVE.is_file():
            raise ValueError()
        with ARCHIVE.open("rb") as stream:
            raw = stream.read(2097153)
        if len(raw) > 2097152:
            raise ValueError()
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError()
        rows = {}
        for group in ("archive", "sessions"):
            if not isinstance(data.get(group, []), list):
                raise ValueError()
            for item in data.get(group, []):
                row = project(item)
                if row:
                    rows[row[0]] = row[1:]
        active = project(data.get("active"))
        if active:
            rows.pop(active[0], None)
        return [rows[k] for k in sorted(rows, reverse=True)[:100]], active, ""
    except (ValueError, OSError, RecursionError):
        return [], None, "Cannot read this archive. Check its format and size on the receiving device."


class PSVHistory(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "PSV history | Session timing and cycle totals only"

    def on_webhook(self, path, request):
        rows, active, message = history()
        day = request.args.get("day", "")
        days = list(dict.fromkeys(r[0] for r in rows))
        if day in days:
            rows = [r for r in rows if r[0] == day]
        else:
            day = ""
        try:
            num = int(request.args.get("p", "1"))
        except ValueError:
            num = 1
        pages = max(1, (len(rows)+19)//20)
        num = max(1, min(pages, num))
        return page("psv", VIEW, rows=rows[(num-1)*20:num*20], day=day, days=days, num=num,
                    pages=pages, message=message, total=len(rows), active=active)


VIEW = """
<p>Session summaries only · Up to 100 saved sessions · Device local time</p>
{% if active %}<p class="notice">Latest checkpoint · {{ active[1] }} {{ active[2] }} · {{ active[4] }} cycles</p>{% endif %}
<section class="panel" id="history"><h2>Completed sessions · {{ total }}</h2>
{% if message %}<p>{{ message }}</p>{% elif days %}
<form class="row"><select name="day" aria-label="Day"><option value="">All dates</option>
{% for d in days %}<option{% if d==day %} selected{% endif %}>{{ d }}</option>{% endfor %}</select><button>Filter</button></form>
<div style="overflow:auto"><table><thead><tr><th>Date</th><th>Start</th><th>Duration</th><th>Cycles</th></tr></thead>
<tbody>{% for r in rows %}<tr>{% for v in r %}<td>{{ v }}</td>{% endfor %}</tr>{% endfor %}</tbody></table></div>
<div class="row">{% if num>1 %}<a href="?p={{ num-1 }}&amp;day={{ day }}#history">Newer</a>{% endif %}
<small>Page {{ num }} of {{ pages }}</small>{% if num<pages %}<a href="?p={{ num+1 }}&amp;day={{ day }}#history">Older</a>{% endif %}</div>
{% else %}No completed sessions yet.{% endif %}</section>
<p>This viewer reads existing records. It does not collect or store survey data.</p>"""

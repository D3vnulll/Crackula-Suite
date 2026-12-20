"""Read local health counters without shell commands or any device identifiers."""
from collections import deque
from datetime import datetime
import shutil
import threading
import time
from pathlib import Path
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



def read_metric(kind):
    try:
        if kind == "CPU temperature":
            return "%.1f °C" % (int(Path("/sys/class/thermal/thermal_zone0/temp").read_text()) / 1000)
        if kind == "Memory used":
            values = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                key, value = line.split(":", 1)
                if key in ("MemTotal", "MemAvailable"):
                    values[key] = int(value.split()[0])
            return "%.0f%%" % (100 - 100 * values["MemAvailable"] / values["MemTotal"])
        if kind == "Disk free":
            return "%.2f GiB" % (shutil.disk_usage("/").free / (1024 ** 3))
        if kind == "Uptime":
            minutes = int(float(Path("/proc/uptime").read_text().split()[0])) // 60
            return "%dd %02dh %02dm" % (minutes // 1440, minutes // 60 % 24, minutes % 60)
    except (OSError, ValueError, IndexError, KeyError, ZeroDivisionError, OverflowError):
        return "Unavailable"


class Health(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Vitals | Temperature, memory, storage and uptime"

    def __init__(self):
        self.history = deque(maxlen=60)
        self.guard = threading.Lock()
        self.last = None

    def on_webhook(self, path, request):
        labels = ["CPU temperature", "Memory used", "Disk free", "Uptime"]
        with self.guard:
            # One reading per minute while the page is in use. No SD card writes.
            now = time.monotonic()
            if self.last is None or now - self.last >= 60:
                self.history.appendleft((datetime.now().strftime("%H:%M"), [read_metric(k) for k in labels]))
                self.last = now
            rows = list(self.history)
        return page("health", VITALS, cards=list(zip(labels, rows[0][1])), rows=rows)


VITALS = """
<p>Local readings · Updated at {{ rows[0][0] }} · <a href="">Refresh</a></p>
<div class="grid">{% for name,value in cards %}
<section class="panel"><label>{{ name|upper }}</label><big>{{ value }}</big></section>{% endfor %}</div>
<section class="panel" style="overflow:auto"><h2>Recent readings</h2>
<p>Up to 60 samples in memory. This page refreshes once per minute while visible.</p>
<table><thead><tr><th>Time</th><th>CPU</th><th>RAM</th><th>Free</th><th>Uptime</th></tr></thead>
<tbody>{% for ts,vals in rows %}<tr><td>{{ ts }}</td>{% for v in vals %}<td>{{ v }}</td>{% endfor %}</tr>{% endfor %}</tbody></table>
</section><script>setInterval(()=>{if(!document.hidden)location.reload();},60000);</script>"""

"""Clock and calendar. Adapted from the LoganMD / NeonLightning clock plugin."""
from datetime import datetime
import pwnagotchi.ui.fonts as fonts
from pwnagotchi.ui.components import LabeledValue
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



class PwnClock(plugins.Plugin):
    __author__ = "LoganMD, NeonLightning / Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Clock | Local date, time and optional display position"
    attached = False

    def on_ui_setup(self, ui):
        opts = self.options
        if opts.get("display", True) is not True or self.attached:
            return
        try:
            x, y = int(opts.get("x", ui.width() - 52)), int(opts.get("y", ui.height() - 32))
            if x < 0 or y < 0 or x + 48 > ui.width() or y + 18 > ui.height():
                return
        except (ValueError, TypeError, AttributeError):
            return
        # Community-specific names avoid collisions with the legacy clock.
        for suffix, offset in (("date", 0), ("time", 9)):
            ui.add_element("cc_" + suffix, LabeledValue(color=0, label="", value="",
                           position=(x, y + offset), label_font=fonts.Small, text_font=fonts.Small))
        self.attached = True
        self.on_ui_update(ui)

    def on_ui_update(self, ui):
        if self.attached:
            now = datetime.now()
            ui.set("cc_date", now.strftime("%d %b"))
            ui.set("cc_time", now.strftime("%H:%M"))

    def on_unload(self, ui):
        if self.attached:
            self.attached = False
            ui.remove_element("cc_date")
            ui.remove_element("cc_time")

    def on_webhook(self, path, request):
        now = datetime.now().astimezone()
        return page("clock", CLOCK, date=now.strftime("%A, %d %B %Y"),
                    stamp=now.strftime("%H:%M:%S"), offset=now.strftime("%z"),
                    visible=self.attached)


CLOCK = """
<p>Device time at page load</p><div class="grid">
<section class="panel"><label>{{ date }}</label><big id="stamp">{{ stamp }}</big>
<p>UTC {{ offset }} · Display {{ 'on' if visible else 'off' }}</p></section></div>
<script>
const start=performance.now(), clock=document.getElementById('stamp');
const [h,m,s]=clock.textContent.split(':').map(Number);
setInterval(()=>{
 const t=h*3600+m*60+s+Math.floor((performance.now()-start)/1000);
 if(t>=86400){location.reload();return;}
 clock.textContent=[Math.floor(t/3600), Math.floor(t/60)%60,t%60].map(n=>String(n).padStart(2,'0')).join(':');
},1000);
</script>"""

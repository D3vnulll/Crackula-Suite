"""Three-panel activity strip. Only fixed labels are accepted from other plugins."""
from collections import deque
from threading import Lock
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


PANELS = {
    "wake": ("The crypt wakes.", "awake", "(o_o)"),
    "look": ("A noise in the hall.", "look_l", "(<_<)"),
    "sleep": ("Five more minutes.", "sleep", "(-.-) z"),
    "pager": ("The bell rings!", "intense", "(!.!)"),
    "night_watch": ("The watch begins.", "look_r_happy", "(>_>)"),
    "resolved": ("Back from the dead.", "happy", "(^_^)"),
    "drop": ("A letter arrives.", "excited", "(*_*)"),
    "layout": ("Moving day.", "smart", "(o.O)"),
    "cartridges": ("A new world opens.", "cool", "(B_B)"),
    "faces": ("A fresh disguise.", "grateful", "(u_u)"),
}


class Comic(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Crypt Comic | Three-panel strip and local PNG export"

    def __init__(self):
        self.events = deque(["wake","look","sleep"], maxlen=3)
        self.guard = Lock()

    def activity(self, kind):
        if kind in PANELS:
            with self.guard:
                self.events.append(kind)

    def on_webhook(self, path, request):
        with self.guard:
            current = list(self.events)
        studio = plugins.loaded.get("crackula_faces")
        art = studio.comic_art() if callable(getattr(studio, "comic_art", None)) else {}
        return page("comic", COMIC, panels=PANELS, current=current, art=art)


COMIC = """
<p>Three recent Community moments. A starter story fills empty panels until events arrive.
Select a different scene to remix a panel.</p>
<div class="panel"><div class="art"><canvas width="1080" height="300" id="strip" style="width:100%;display:block" aria-label="Three-panel comic"></canvas></div>
<div class="grid">{% for choice in current %}<div><label for="p{{ loop.index }}">PANEL {{ loop.index }}</label>
<select id="p{{ loop.index }}">{% for k,v in panels.items() %}<option value="{{ k }}"{% if choice==k %} selected{% endif %}>{{ v[0] }}</option>{% endfor %}</select></div>{% endfor %}</div>
<div class="row"><button id="export" disabled>Save PNG</button><a href="">Latest events</a></div>
</div><p>Only activity types appear. Install Face Studio for pixel portraits.</p>
<script>
const panels={{ panels|tojson }}, art={{ art|tojson }};
const canvas=document.getElementById('strip'),ctx=canvas.getContext('2d'), btn=document.getElementById('export');
const selects=[...document.querySelectorAll('main select')];
const pictures={};
function paint(){
  ctx.fillStyle='#ffeed1';ctx.fillRect(0,0,1080,300);ctx.textAlign='center';ctx.imageSmoothingEnabled=false;
  selects.forEach((s,i)=>{
    const x=360*i,[caption,pose,face]=panels[s.value];
    ctx.fillStyle='#211728';ctx.fillRect(x+8,8,344,284);
    ctx.fillStyle=['#ffe2ce','#c6f2de','#e4d5ff'][i];ctx.fillRect(x+12,12,336,222);
    if(pictures[pose]){
      ctx.globalCompositeOperation='multiply';ctx.drawImage(pictures[pose],x+22,72,315,105);ctx.globalCompositeOperation='source-over';
    }else{ctx.fillStyle='#211728';ctx.font='bold 62px monospace';ctx.fillText(face,x+180,146);}
    ctx.font='bold 18px monospace';ctx.fillStyle='#211728';ctx.fillText('0'+(i+1),x+40,40);
    ctx.fillStyle='#fff3db';ctx.font='bold 21px monospace';ctx.fillText(caption,x+180,271,309);
  });
  btn.disabled=false;
}
for(const s of selects)s.onchange=paint;
Promise.all(Object.entries(art).map(async([k,b])=>{
  const img=new Image();img.src='data:image/png;base64,'+b;
  try{await img.decode();pictures[k]=img;}catch(e){}
})).then(paint);
btn.onclick=()=>{const link=document.createElement('a');link.download='crypt-comic.png';link.href=canvas.toDataURL();link.click();};
</script>"""

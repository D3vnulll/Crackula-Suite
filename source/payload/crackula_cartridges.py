"""Data-only cartridges. Imported JSON is validated as a visual preset and game settings."""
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

# Embedded only in modules that accept writes. The receiving web app owns authentication.
from pathlib import Path
import json
import os
import tempfile
import threading
import time
from flask import abort, redirect, current_app

STORE = Path("/var/lib/crackula-community/pages")
GUARD = threading.RLock()
FIELD = """{% if csrf_token is defined %}<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">{% endif %}"""


def authorize(req):
    # Fail closed on images without the host's session and CSRF integration.
    if req.method != "POST" or "csrf" not in current_app.extensions:
        abort(403)
    if req.content_length is None or req.content_length > 65536:
        abort(413)
    from flask_wtf.csrf import validate_csrf
    try:
        validate_csrf(req.form.get("csrf_token"))
    except Exception:
        abort(403)
    return req.form


def saved(name, empty):
    p = STORE / (name + ".json")
    if STORE.is_symlink() or p.is_symlink():
        abort(409)
    if not p.exists():
        return empty
    try:
        if p.stat().st_size > 512000:
            abort(409)
        obj = json.loads(p.read_bytes())
        if type(obj) is not type(empty):
            abort(409)
        return obj
    except (ValueError, OSError):
        abort(409)


def store_local(name, obj):
    # The file name is a code constant. Keep runtime state out of the plugin tree.
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if STORE.is_symlink():
        abort(409)
    fd, path = tempfile.mkstemp(dir=str(STORE))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(json.dumps(obj, ensure_ascii=False).encode())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(path, str(STORE / (name + ".json")))
    finally:
        if os.path.exists(path):
            os.unlink(path)


def signal_event(kind):
    # Only a predefined activity label crosses module boundaries. No submitted text.
    for plugin in ("comic", "faces"):
        receiver = getattr(plugins.loaded.get("crackula_" + plugin), "activity", None)
        if callable(receiver):
            receiver(kind)


def clean_text(form, key, limit):
    value = form.get(key, "").strip()
    if not value or len(value) > limit or any(ord(c) < 32 and c not in "\r\n\t" for c in value):
        abort(400)
    return value


def back_to(name):
    return redirect("/plugins/crackula_" + name, code=303)


THEMES = ("crackula midnight_ass nocturne_fac cyber unicorn hacker_robot evil_hacker nightbyte "
          "abyssal ult_hacker clockwork cosmic oni_samurai forest_familiar arcade_phantom").split()
PRESETS = [
    dict(theme="crackula", difficulty=3, palette="ember"),
    dict(theme="cosmic", difficulty=4, palette="violet"),
    dict(theme="forest_familiar", difficulty=5, palette="mint"),
]


def check(value):
    # Reject unexpected fields, arbitrary strings, nested content and code.
    if (not isinstance(value, dict) or set(value) != {"theme", "difficulty", "palette"}
            or value["theme"] not in THEMES or type(value["difficulty"]) is not int
            or not 2 <= value["difficulty"] <= 7
            or value["palette"] not in ("ember", "mint", "violet")):
        abort(400)
    return value


class Cartridges(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Cursed Cartridges | Visual presets, JSON exchange and memory game"

    def on_webhook(self, path, request):
        studio = plugins.loaded.get("crackula_faces")
        paired = callable(getattr(studio, "set_theme", None))
        if request.method == "POST":
            form = authorize(request)
            try:
                preset = check(dict(theme=form.get("theme"), palette=form.get("palette"),
                                    difficulty=int(form.get("difficulty",""))))
            except ValueError:
                abort(400)
            with GUARD:
                if paired:
                    studio.set_theme(preset["theme"], studio.overrides or {})
                store_local("cartridges", preset)
                signal_event("cartridges")
            return back_to("cartridges")
        active = check(saved("cartridges", PRESETS[0]))
        return page("cartridges", LIBRARY, active=active, presets=PRESETS, themes=THEMES,
                    current=studio.theme() if paired else None)


LIBRARY = """
<p>Load a color palette and a memory challenge. {% if current %}Loading also changes Face Studio on this Pi.
{% else %}Face Studio is optional. Its theme setting is preserved in exports.{% endif %}</p>
<form method="post" class="panel">""" + FIELD + """
<div class="row"><label for="preset">CARTRIDGE</label><select id="preset">
<option>Active cartridge</option><option>Midnight crypt</option><option>Cosmic explorer</option><option>Forest familiar</option></select>
{% if current %}<button type="button" class="secondary" id="capture">Use display theme</button>{% endif %}</div>
<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(170px,1fr))">
<div><label for="theme">FACE THEME</label><select name="theme" id="theme">
{% for n in themes %}<option value="{{ n }}">{{ n|replace('_',' ')|title }}</option>{% endfor %}</select></div>
<div><label for="palette">GAME PALETTE</label><select name="palette" id="palette"><option>ember</option><option>mint</option><option>violet</option></select></div>
<div><label for="difficulty">SYMBOLS TO REMEMBER</label><select name="difficulty" id="difficulty">
{% for i in range(2,8) %}<option>{{ i }}</option>{% endfor %}</select></div></div>
<div class="row"><button id="load">Load cartridge</button>
<button type="button" class="secondary" id="export">Export JSON</button>
<input id="import" type="file" accept=".json,application/json" aria-label="Import preset"></div>
<p class="notice" role="status" id="note">Active · {{ active.theme }} / {{ active.palette }} / {{ active.difficulty }} symbols</p>
</form>
<section class="panel"><h2>Echo chamber</h2><p>Memorize the sequence, then repeat it with the four buttons. The game previews your selected settings.</p>
<big id="sequence" aria-live="polite">—</big><div class="row" id="pads"><button id="start">Start</button>
{% for i in range(1,5) %}<button class="pad" disabled>{{ i }}</button>{% endfor %}</div></section>
<script>
const $=id=>document.getElementById(id), presets=[{{ active|tojson }},...{{ presets|tojson }}];
const colors={ember:'#ff9588',mint:'#b1efd2',violet:'#d9b4ff'}, pads=[...document.querySelectorAll('.pad')];
let seq=[],pos=0,timer;
function read(){return {theme:$('theme').value,palette:$('palette').value,difficulty:Number($('difficulty').value)};}
function preview(){
  clearTimeout(timer);
  for(const pad of pads){pad.style.background=colors[read().palette];pad.disabled=true;}
  $('sequence').textContent='—';$('start').disabled=false;
}
function fill(data){
  if(!data||Object.keys(data).sort().join()!=='difficulty,palette,theme'||
     !{{ themes|tojson }}.includes(data.theme)||!Object.keys(colors).includes(data.palette)||
     !Number.isInteger(data.difficulty)||data.difficulty<2||data.difficulty>7)throw Error();
  for(const k of Object.keys(data))$(k).value=data[k];
  preview();
}
fill(presets[0]);
$('preset').onchange=()=>fill(presets[$('preset').selectedIndex]);
for(const id of ['theme','difficulty','palette'])$(id).onchange=preview;
if($('capture'))$('capture').onclick=()=>{$('theme').value={{ current|tojson }};preview();};
$('export').onclick=()=>{
 const link=document.createElement('a');link.download='cartridge.json';
 link.href=URL.createObjectURL(new Blob([JSON.stringify(read(),null,2)],{type:'application/json'}));
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000);
};
$('import').onchange=async()=>{
 const file=$('import').files[0];if(!file)return;
 try{if(file.size>2048)throw Error();fill(JSON.parse(await file.text()));$('note').textContent='Preview loaded. Choose Load cartridge to apply.';}
 catch(e){$('note').textContent='Invalid cartridge. Choose a Community preset JSON file.';}
};
$('start').onclick=()=>{
  pos=0;seq=Array.from({length:read().difficulty},()=>1+Math.floor(Math.random()*4));
  $('sequence').textContent=seq.join('  ·  ');$('start').disabled=true;
  timer=setTimeout(()=>{$('sequence').textContent='Your turn';pads.forEach(b=>b.disabled=false);},2400);
};
for(const pad of pads)pad.onclick=()=>{
  const ok=Number(pad.textContent)===seq[pos++];
  if(ok&&pos<seq.length){$('sequence').textContent=pos+' of '+seq.length;return;}
  $('sequence').textContent=ok?'Perfect recall!':'Try again';$('start').disabled=false;pads.forEach(b=>b.disabled=true);
};
</script>"""

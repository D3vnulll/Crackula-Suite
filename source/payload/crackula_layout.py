"""Per-mode native display coordinates. No edits to firmware or the host layout files."""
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


PROFILES = ("AUTO", "PSV", "MANU")
# Pixel estimates for the preview. Widget text and device identifiers stay off the web.
SIZES = {"face":(122,42), "name":(72,10), "mode":(25,11), "uptime":(65,11),
         "status":(120,39), "cc_time":(46,9), "cc_date":(46,9)}


class Layout(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Display Layout | Per-mode positions for face, clock and text widgets"

    def __init__(self):
        self.guard = threading.RLock()
        self.original = {}
        self.profiles = {}
        self.mode = "MANU"
        self.size = (250,122)
        self.ui = None

    def on_loaded(self):
        try:
            self.profiles = saved("layout", {})
        except Exception:
            self.profiles = {}

    def on_ui_setup(self, ui):
        self.ui = ui
        self.on_ui_update(ui)

    def discover(self):
        ui = self.ui
        state = getattr(getattr(ui, "_state", None), "_state", None)
        if state is None:
            state = getattr(ui, "elements", None)
        if not isinstance(state, dict):
            return {}
        self.size = (int(ui.width()), int(ui.height()))
        mode = str(getattr(state.get("mode") or state.get("core:mode"), "value", "")).strip().upper()
        self.mode = "AUTO" if mode == "AI" else mode if mode in PROFILES else self.mode
        widgets = {}
        for k in SIZES:
            obj = state.get(k) or state.get("core:" + k)
            xy = getattr(obj, "xy", None)
            if isinstance(xy,(tuple,list)) and len(xy) == 2:
                widgets[k] = obj
                if k not in self.original or self.original[k][0] is not obj:
                    self.original[k] = (obj, tuple(xy))
        return widgets

    def bounds(self, k):
        width, height = SIZES[k]
        return max(0,self.size[0]-width), max(0,self.size[1]-height)

    def position(self, name, key):
        coords = self.profiles.get(name, {}).get(key)
        xmax, ymax = self.bounds(key)
        if (isinstance(coords, list) and len(coords)==2 and all(type(n) is int for n in coords)
                and 0 <= coords[0] <= xmax and 0 <= coords[1] <= ymax):
            return tuple(coords)
        return self.original[key][1]

    def apply(self, restore=False):
        for key, obj in self.discover().items():
            custom = not restore and key in self.profiles.get(self.mode, {})
            xy = self.position(self.mode, key) if custom else self.original[key][1]
            if key == "face" and hasattr(obj, "overrides"):
                if custom:
                    obj.layout_xy = xy
                elif "layout_xy" in vars(obj):
                    del obj.layout_xy
            elif obj.xy != xy:
                obj.xy = xy

    def on_ui_update(self, ui):
        with self.guard:
            self.ui = ui
            self.apply()

    def on_unload(self, ui):
        with self.guard:
            self.apply(restore=True)
            self.ui = None
            self.original = {}

    def on_webhook(self, path, request):
        form = authorize(request) if request.method == "POST" else None
        with self.guard:
            widgets = self.discover()
            profile = (form if form is not None else request.args).get("profile", self.mode)
            if profile not in PROFILES:
                abort(400)
            if form is not None:
                if not widgets:
                    abort(409)
                profiles = dict(self.profiles)
                if form.get("action") == "reset":
                    profiles.pop(profile, None)
                elif form.get("action") == "save":
                    try:
                        proposed = json.loads(form.get("positions",""))
                    except (ValueError, RecursionError):
                        abort(400)
                    if not isinstance(proposed,dict) or set(proposed)!=set(widgets):
                        abort(400)
                    for key, point in proposed.items():
                        if (not isinstance(point,list) or len(point)!=2 or
                            any(type(v) is not int or v<0 or v>limit for v,limit in zip(point,self.bounds(key)))):
                            abort(400)
                    profiles[profile] = proposed
                else:
                    abort(400)
                store_local("layout", profiles)
                self.profiles = profiles
                self.apply()
                signal_event("layout")
                return back_to("layout?profile=" + profile)
            data = {k:[*self.position(profile,k),*SIZES[k]] for k in widgets}
            return page("layout", EDIT, profiles=PROFILES, active=self.mode, chosen=profile, size=self.size, data=data)


EDIT = """
<p>Active display · {{ active }} &nbsp; / &nbsp; {{ size[0] }} × {{ size[1] }} pixels. Drag a box or enter its coordinates.
Boxes approximate widget size. Changes take effect on the next matching display refresh.</p>
<div class="row">{% for p in profiles %}<a class="tag" {% if p==chosen %}style="color:#ffb598;background:#493448"{% endif %} href="?profile={{ p }}">{{ p }}</a>{% endfor %}</div>
{% if data %}<form class="panel" style="margin-top:16px" method="post">""" + FIELD + """
<input type="hidden" name="profile" value="{{ chosen }}"><input type="hidden" name="positions" id="positions">
<div id="screen" style="background:#f9efd6;position:relative;overflow:hidden;aspect-ratio:{{ size[0] }}/{{ size[1] }};margin-bottom:20px;touch-action:none"></div>
<div class="row"><select id="widget" aria-label="Widget"></select>
<label>X <input id="x" style="width:82px" type="number" min="0"></label>
<label>Y <input id="y" style="width:82px" type="number" min="0"></label>
<button name="action" value="save">Save {{ chosen }}</button><button name="action" value="reset" class="secondary">Restore defaults</button></div>
<p class="notice" role="status" id="dirty"></p></form>
<script>
const data={{ data|tojson }}, [w,h]={{ size|tojson }}, $=id=>document.getElementById(id);
const board=$('screen'), menu=$('widget'), boxes={};
function move(k,x,y,dirty=true){
 const p=data[k];p[0]=Math.max(0,Math.min(w-p[2],Math.round(x)));p[1]=Math.max(0,Math.min(h-p[3],Math.round(y)));
 const box=boxes[k];box.style.left=p[0]*100/w+'%';box.style.top=p[1]*100/h+'%';
 if(menu.value===k){$('x').value=p[0];$('y').value=p[1];}
 if(dirty)$('dirty').textContent='Unsaved changes';
}
function select(k){
 menu.value=k;
 for(const [id,b] of Object.entries(boxes)){b.style.zIndex=id===k?2:1;b.style.outline=id===k?'3px solid #941447':'';}
 const p=data[k];$('x').max=Math.max(0,w-p[2]);$('y').max=Math.max(0,h-p[3]);move(k,p[0],p[1],false);
}
for(const [k,p] of Object.entries(data)){
 const box=document.createElement('button');box.type='button';box.textContent=k;boxes[k]=box;
 box.style.cssText='position:absolute;padding:0;overflow:hidden;border:1px solid #27203a;border-radius:3px;touch-action:none;font:600 clamp(8px,2vw,14px) monospace;cursor:grab;color:#211728';
 box.style.background=k.startsWith('cc_')?'#ffb598':'#a9d8e6';box.style.width=p[2]*100/w+'%';box.style.height=p[3]*100/h+'%';
 menu.add(new Option(k,k));board.append(box);move(k,p[0],p[1],false);
 box.onpointerdown=e=>{
   select(k);box.setPointerCapture(e.pointerId);
   const dx=e.clientX,dy=e.clientY,x=p[0],y=p[1];
   box.onpointermove=t=>move(k,x+(t.clientX-dx)*w/board.clientWidth,y+(t.clientY-dy)*h/board.clientHeight);
   box.onlostpointercapture=()=>box.onpointermove=null;
 };
 box.onclick=()=>select(k);
}
menu.onchange=()=>select(menu.value);select(menu.value);
$('x').onchange=$('y').onchange=()=>move(menu.value,Number($('x').value),Number($('y').value));
menu.form.onsubmit=()=>$('positions').value=JSON.stringify(Object.fromEntries(Object.entries(data).map(([k,p])=>[k,p.slice(0,2)])));
</script>{% else %}<p>No supported widgets have registered on this display yet.</p>{% endif %}"""

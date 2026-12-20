"""Face Studio. Adapted from the Crackula Suite native face widget. GPL-3.0."""
import base64
import gzip
import io
import json
from pathlib import Path
from functools import lru_cache

from PIL import Image
import pwnagotchi.ui.faces as faces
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


MOODS = {"pager":"intense", "night_watch":"look_r_happy", "resolved":"happy",
         "drop":"excited", "layout":"smart", "cartridges":"cool", "faces":"grateful"}

@lru_cache(maxsize=1)
def artwork():
    # The bundle contains only fixed grids and PNG frames, never a saved profile.
    with gzip.open(str(Path(__file__).with_suffix(".json.gz")), "rt", encoding="ascii") as f:
        return json.load(f)


@lru_cache(maxsize=32)
def sprite(theme, event, frame, width):
    raw = artwork()[theme][event][frame]
    if frame:
        with Image.open(io.BytesIO(base64.b64decode(raw))) as image:
            return image.copy()
    # Black is set in the stored grid. Pillow's 1-bit canvas uses the opposite convention.
    image = Image.new("1", (126, 42), 1)
    image.putdata([0 if b == "1" else 1 for b in raw])
    if width != 126:
        image = image.resize((width, width // 3), getattr(Image, "Resampling", Image).NEAREST)
    return image


def preview(theme, event):
    buf = io.BytesIO()
    sprite(theme, event, 0, 126).save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


class FaceStudioFaceWidget:
    """Preserve native face state and delegate unknown expressions to the original."""
    def __init__(self, base, theme, options):
        self.base = base
        self.theme = theme
        self.options = options
        self.overrides = {}
        self.flash = None
        self.until = 0

    def __getattr__(self, name):
        return getattr(self.base, name)

    @property
    def value(self):
        return self.base.value

    @value.setter
    def value(self, new):
        self.base.value = new

    def draw(self, canvas, drawer):
        try:
            event = next((name for name in artwork()[self.theme]
                          if self.value is not None and getattr(faces, name.upper(), None) == self.value), None)
            if self.until > time.monotonic():
                event = self.flash
            if event:
                event = self.overrides.get(event, event)
                # Match expressions only. No polling, timers, activity data or boot overlay.
                if hasattr(self, "layout_xy"):
                    x, y = self.layout_xy
                else:
                    x, y = self.base.xy
                    x = max(0, int(self.options.get("x", x)))
                    y = max(0, int(self.options.get("y", y)))
                width = min(int(self.options.get("width", 126)), canvas.width - x,
                            3 * (canvas.height - y), 126)
                if width >= 36:
                    canvas.paste(sprite(self.theme, event, 0, width), (x, y))
                    return
        except (ValueError, KeyError, TypeError, OSError, AttributeError):
            pass
        self.base.draw(canvas, drawer)


class FaceStudio(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Face Studio | Native expressions and expanded artwork gallery"
    widget = None
    selected = None
    overrides = None

    def activity(self, kind):
        if self.widget and kind in MOODS:
            self.widget.flash = MOODS[kind]
            self.widget.until = time.monotonic() + 15

    def on_loaded(self):
        try:
            prefs = saved("faces", {})
            if prefs.get("theme") in artwork():
                self.selected = prefs["theme"]
                self.overrides = prefs.get("overrides", {})
                self.refresh()
        except Exception:
            # A damaged local preference must not stop native display startup.
            self.selected, self.overrides = None, {}

    def refresh(self):
        if self.widget:
            self.widget.theme = self.theme()
            self.widget.overrides = self.overrides or {}

    def comic_art(self):
        theme = self.theme()
        return {event:preview(theme, (self.overrides or {}).get(event, event)) for event in artwork()[theme]}

    def set_theme(self, theme, overrides):
        if theme not in artwork() or not all(k in artwork()[theme] and v in artwork()[theme]
                                              for k,v in overrides.items()):
            abort(400)
        with GUARD:
            store_local("faces", {"theme":theme, "overrides":overrides})
            self.selected, self.overrides = theme, overrides
            self.refresh()

    def theme(self):
        value = self.selected or getattr(self, "options", {}).get("theme", "crackula")
        return value if isinstance(value, str) and value in artwork() else "crackula"

    def on_ui_setup(self, ui):
        state = getattr(getattr(ui, "_state", None), "_state", None)
        if state is None:
            state = getattr(ui, "elements", None)
        if not isinstance(state, dict):
            return
        key = next((k for k in ("face", "core:face") if k in state), None)
        # Leave other renderers in place. Gallery access does not require the display.
        if key and type(state[key]).__name__ == "Text" and self.widget is None:
            self.widget = FaceStudioFaceWidget(state[key], self.theme(), self.options)
            self.state, self.key = state, key
            state[key] = self.widget
            self.refresh()

    def on_unload(self, ui):
        if self.widget is not None and self.state.get(self.key) is self.widget:
            self.state[self.key] = self.widget.base
        self.widget = None

    def on_webhook(self, path, request):
        themes = artwork()
        if request.method == "POST":
            form = authorize(request)
            theme = form.get("theme")
            if theme not in themes:
                abort(400)
            mappings = {k:form.get("map_"+k, k) for k in themes[theme]}
            self.set_theme(theme, {k:v for k,v in mappings.items() if k != v})
            signal_event("faces")
            return back_to("faces")
        active = self.widget.theme if self.widget else self.theme()
        theme = request.args.get("theme", active)
        if theme not in themes:
            theme = active
        return page("faces", GALLERY, themes=list(themes), theme=theme, active=active,
                    attached=self.widget is not None, mapping=self.overrides or {}, events=list(themes[theme]),
                    cards=[(event, preview(theme, event), frames[1], frames[2])
                           for event, frames in themes[theme].items()])


GALLERY = """
<p>Browse the native expressions. Open a card to compare its two expanded portraits.</p>
<div class="panel">
<form method="get" class="row"><select name="theme" aria-label="Theme">
{% for n in themes %}<option value="{{ n }}"{% if n==theme %} selected{% endif %}>{{ n|replace('_',' ')|title }}</option>{% endfor %}
</select><button>Preview theme</button><span>Display · {{ active if attached else 'Gallery only' }}</span></form>
<p style="margin-top:16px">Choose an expression for any activity below. Save to apply it on the next display refresh.</p></div>
<form method="post">""" + FIELD + """
<input type="hidden" name="theme" value="{{ theme }}">
<div class="row" style="margin-top:18px"><button id="apply">Apply {{ theme|replace('_',' ')|title }}</button>
<button type="button" class="secondary" onclick="for(const s of this.form.querySelectorAll('select'))s.value=s.name.slice(4)">Reset mappings</button></div>
<div class="grid">{% for name,small,a,b in cards %}
<section class="panel"><label>{{ name|replace('_',' ')|upper }}</label>
<div class="art"><img width="252" alt="{{ name }}" data-art="{{ name }}" src="data:image/png;base64,{{ small }}"></div>
<select name="map_{{ name }}" aria-label="Expression for {{ name }}" style="margin-bottom:14px">
{% for opt in events %}<option value="{{ opt }}"{% if opt==mapping.get(name,name) %} selected{% endif %}>{{ opt|replace('_',' ') }}</option>{% endfor %}</select>
<details><summary>Expanded portraits</summary>{% for src in [a,b] %}
<div class="art"><img loading="lazy" alt="{{ name }} frame {{ loop.index }}" src="data:image/png;base64,{{ src }}"></div>
{% endfor %}</details></section>{% endfor %}</div></form>
<script>
const images=Object.fromEntries([...document.querySelectorAll('[data-art]')].map(img=>[img.dataset.art,img.src]));
const selects=document.querySelectorAll('select[name^=map_]');
function paint(){for(const s of selects)s.closest('section').querySelector('img').src=images[s.value];}
for(const s of selects)s.onchange=paint;
document.querySelector('button.secondary').addEventListener('click',paint);paint();
</script>"""

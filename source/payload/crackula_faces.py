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

NAV = dict(crypt="The Crypt", faces="Face Studio", pet="Cyber Tamagotchi",
           clock="Clock", health="Vitals", battery="PiSugar", flatline="Flatline")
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
.art{padding:12px;background:#efe8d7;border-radius:9px;margin:10px 0 14px}
.art img{mix-blend-mode:multiply;margin:auto}strong{color:#fff}summary{cursor:pointer;color:#ecd1fa}
table{width:100%;text-align:left;font:14px/2 monospace}td{border-top:1px solid #493e56}
@media(max-width:520px){header{padding-top:16px}nav a{font-size:12px;padding:7px}main{padding-top:24px}.panel{padding:14px}}
</style></head>
<body><header><a class="brand" href="/plugins">CRACKULA</a>
<nav>{% for key,name in links %}<a href="/plugins/crackula_{{ key }}"{% if name==title %} aria-current="page"{% endif %}>{{ name }}</a>{% endfor %}</nav></header>
<main><h1>{{ title }}</h1>"""
END = """<footer>Crackula Community 1.0 &nbsp; / &nbsp; <a href="/plugins">All Pwnagotchi plugins</a></footer>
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
            if event:
                # Match expressions only. No polling, timers, activity data or boot overlay.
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
    __version__ = "1.0.0"
    __license__ = "GPL3"
    __description__ = "Face Studio | Native expressions and expanded artwork gallery"
    widget = None

    def theme(self):
        value = getattr(self, "options", {}).get("theme", "crackula")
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

    def on_unload(self, ui):
        if self.widget is not None and self.state.get(self.key) is self.widget:
            self.state[self.key] = self.widget.base
        self.widget = None

    def on_webhook(self, path, request):
        themes = artwork()
        active = self.widget.theme if self.widget else self.theme()
        theme = request.args.get("theme", active)
        if theme not in themes:
            theme = active
        return page("faces", GALLERY, themes=list(themes), theme=theme, active=active,
                    attached=self.widget is not None,
                    cards=[(event, preview(theme, event), frames[1], frames[2])
                           for event, frames in themes[theme].items()])


GALLERY = """
<p>Browse the native expressions. Open a card to compare its two expanded portraits.</p>
<div class="panel">
<form method="get" class="row"><select name="theme" aria-label="Theme">
{% for n in themes %}<option value="{{ n }}"{% if n==theme %} selected{% endif %}>{{ n|replace('_',' ')|title }}</option>{% endfor %}
</select><button>Preview theme</button><span>Display · {{ active if attached else 'Gallery only' }}</span></form>
<p style="margin-top:16px">To use this theme, set <code>theme = "{{ theme }}"</code> in
<code>[main.plugins.crackula_faces]</code> and restart Pwnagotchi.</p></div>
<div class="grid">{% for name,small,a,b in cards %}
<section class="panel"><label>{{ name|replace('_',' ')|upper }}</label>
<div class="art"><img width="252" alt="{{ name }}" src="data:image/png;base64,{{ small }}"></div>
<details><summary>Expanded portraits</summary>{% for src in [a,b] %}
<div class="art"><img loading="lazy" alt="{{ name }} frame {{ loop.index }}" src="data:image/png;base64,{{ src }}"></div>
{% endfor %}</details></section>{% endfor %}</div>"""

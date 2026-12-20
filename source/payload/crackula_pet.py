"""Browser-local edition of Cyber Tamagotchi with the original level curve and sprites."""
import gzip
import json
from functools import lru_cache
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



@lru_cache(maxsize=1)
def assets():
    with gzip.open(str(Path(__file__).with_suffix(".json.gz")), "rt", encoding="ascii") as f:
        return json.load(f)


class Companion(plugins.Plugin):
    __author__ = "Crackula Community"
    __version__ = "1.1.0"
    __license__ = "GPL3"
    __description__ = "Cyber Tamagotchi | Browser-local companions, rooms and training"

    def on_webhook(self, path, request):
        return page("pet", GAME, art=assets())


GAME = """
<p>Raise a companion and unlock a room at each level. Each pet has its own save in this browser.</p>
<div class="grid"><section class="panel">
<div class="row"><select id="pet" aria-label="Companion"></select><strong id="level"></strong></div>
<div class="art" style="position:relative;overflow:hidden;padding:0">
<img id="room" alt="" width="100%" style="opacity:.32">
<img id="pose" alt="Your companion" style="position:absolute;height:90%;left:50%;bottom:4%;transform:translateX(-50%)">
</div>
<label for="home">ROOM</label><select id="home"></select>
<p id="mood" style="margin-top:12px" aria-live="polite"></p>
</section>
<section class="panel"><h2>Care &amp; training</h2>
{% for key in ['food','energy','joy','xp'] %}
<label for="{{ key }}" id="{{ key }}label"></label>
<progress id="{{ key }}" max="100"></progress><br><br>{% endfor %}
<div class="row"><button id="feed">Feed</button><button id="play">Play</button>
<button id="rest">Rest</button><button id="train">Train</button></div>
<p style="margin-top:14px">Training costs 12 food and 15 energy. Play costs 6 food and 8 energy.</p>
</section></div><small id="save"></small>
<script>
"use strict";
const art = {{ art|tojson }};
const $ = id => document.getElementById(id);
const pets = Object.keys(art.pets), rooms = Object.keys(art.rooms);
const key = 'crackula.community.companions.1';
const label = name => name.replace(/_/g,' ').replace(/\\b\\w/g,c=>c.toUpperCase());
const image = b => 'data:image/png;base64,'+b;
const clamp = (n,hi=100) => Math.min(hi,Math.max(0,Number.isFinite(n)?Math.floor(n):0));
let book = {}, current = pets[0], tick = 0, pose = 'idle', timer;
try {
  const saved = JSON.parse(localStorage.getItem(key));
  if (saved && pets.includes(saved.active)) {
    current=saved.active;
    for (const id of pets) {
      const v=saved[id];
      if (v && typeof v === 'object') book[id]={food:clamp(v.food),joy:clamp(v.joy),
        energy:clamp(v.energy),xp:clamp(v.xp,1000000),time:clamp(v.time,Date.now()),home:clamp(v.home,rooms.length-1)};
    }
  }
} catch(e) { /* Private browsing can disable storage. The game still works in memory. */ }
for (const name of pets) $('pet').add(new Option(label(name),name));
$('pet').value=current;
function pet(){
  return book[current] || (book[current]={food:75,energy:85,joy:65,xp:0,home:0,time:Date.now()});
}
// Level n starts after 100, 125, 150 ... additional XP per level.
function rank(p) {
  let n=1, xp=p.xp;
  while (xp>=100+25*(n-1)) { xp-=100+25*(n-1); n++; }
  return {n,xp,goal:100+25*(n-1)};
}
function decay(p){
  const elapsed=Math.floor((Date.now()-p.time)/3600000);
  if(elapsed>0){
    p.food=clamp(p.food-2*elapsed); p.joy=clamp(p.joy-elapsed);
    p.energy=clamp(p.energy+elapsed); p.time+=3600000*elapsed;
  }
}
function draw(){
  $('pose').src=image(art.pets[current][pose][tick++%3]);
}
function show(motion='idle',msg=''){
  const p=pet(); decay(p);
  const r=rank(p);
  $('level').textContent='Lv. '+r.n;
  for (const k of ['food','energy','joy','xp']){
    const v=k==='xp'?r.xp:p[k], limit=k==='xp'?r.goal:100;
    $(k).max=limit; $(k).value=v;
    $(k+'label').textContent=k.toUpperCase()+'    '+v+' / '+limit;
  }
  $('home').options.length=0;
  rooms.forEach((v,i)=>{
    const option=new Option(label(v)+(i>=r.n?' · Lv. '+(i+1):''),String(i));
    option.disabled=i>=r.n; $('home').add(option);
  });
  p.home=Math.min(p.home,r.n-1);
  $('home').value=String(p.home); $('room').src=image(art.rooms[rooms[p.home]]);
  $('train').disabled=p.food<12||p.energy<15;
  $('play').disabled=p.food<6||p.energy<8;
  $('feed').disabled=p.food>=100; $('rest').disabled=p.energy>=100;
  $('mood').textContent=msg || (p.food<18?'Snack time!':p.energy<20?'Ready for a nap.':p.joy<25?'Let’s play!':'Ready for adventure.');
  pose=motion==='idle'&&p.energy<20?'sleepy':motion; tick=0; draw();
  clearTimeout(timer);
  if(motion!=='idle') timer=setTimeout(()=>{pose=pet().energy<20?'sleepy':'idle';draw();},1900);
  book.active=current;
  try {localStorage.setItem(key,JSON.stringify(book)); $('save').textContent='Saved on this browser. Clear site data to reset all pets.';}
  catch(e){$('save').textContent='Storage unavailable. Progress lasts until you close this page.';}
}
const moves={feed:[35,0,3,4,'eat','A midnight snack!'],rest:[0,38,0,4,'rest','A quiet nap.'],
 play:[-6,-8,24,12,'happy','A new game!'],train:[-12,-15,6,25,'train','Practice pays off.']};
for(const name of Object.keys(moves)) $(name).onclick=()=>{
  const p=pet(), before=rank(p).n, [food,energy,joy,xp,motion,msg]=moves[name];
  decay(p);
  if(p.food+food<0 || p.energy+energy<0) return show();
  p.food=clamp(p.food+food); p.energy=clamp(p.energy+energy); p.joy=clamp(p.joy+joy);
  p.xp=clamp(p.xp+xp,1000000);
  if(rank(p).n>before){if(before<rooms.length)p.home=before; show('celebrate','Level up! '+(before<rooms.length?'New room unlocked.':''));}
  else show(motion,msg+' +'+xp+' XP');
};
$('pet').onchange=()=>{current=$('pet').value;show('curious');};
$('home').onchange=()=>{pet().home=Number($('home').value);show();};
show();
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)
  setInterval(()=>{if(!document.hidden)draw();},450);
setInterval(()=>{if(!document.hidden)show();},60000);
</script>"""

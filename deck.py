import json
import os
import socket
import subprocess

from flask import Flask, Response, abort

PORT = 5000
HOME = os.path.expanduser("~")

# Personal settings (your name, your links) live in config.json next to this file.
# config.json is git-ignored, so it never gets published. See config.example.json.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

DEFAULT_CONFIG = {
    "name": "Friend",
    "greeting": "Hi,",
    "sites": [
        {"label": "YouTube", "url": "https://www.youtube.com"},
        {"label": "GitHub", "url": "https://github.com"},
    ],
}

# Line icons (SVG), one size and stroke
ICONS = {
    "sliders": '<path d="M4 21v-7"/><path d="M4 10V3"/><path d="M12 21v-9"/><path d="M12 8V3"/><path d="M20 21v-5"/><path d="M20 12V3"/><path d="M1 14h6"/><path d="M9 8h6"/><path d="M17 16h6"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "keyboard": '<rect width="20" height="14" x="2" y="5" rx="2"/><path d="M6 9h.01"/><path d="M10 9h.01"/><path d="M14 9h.01"/><path d="M18 9h.01"/><path d="M7 14h10"/>',
    "grid": '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
    "vol-mute": '<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="m22 9-6 6"/><path d="m16 9 6 6"/>',
    "vol-on": '<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a10 10 0 0 1 0 14"/>',
    "vol-down": '<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M16 12h6"/>',
    "vol-up": '<path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M16 12h6"/><path d="M19 9v6"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "sun-dim": '<circle cx="12" cy="12" r="4"/><path d="M12 3h.01"/><path d="M12 21h.01"/><path d="M3 12h.01"/><path d="M21 12h.01"/><path d="M5.64 5.64h.01"/><path d="M18.36 18.36h.01"/><path d="M5.64 18.36h.01"/><path d="M18.36 5.64h.01"/>',
    "mic-off": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/><path d="m2 2 20 20"/>',
    "play-pause": '<path d="M4 4l9 8-9 8z"/><path d="M17 5v14"/><path d="M21 5v14"/>',
    "prev": '<path d="M19 20 9 12l10-8v16z"/><path d="M5 19V5"/>',
    "next": '<path d="m5 4 10 8-10 8V4z"/><path d="M19 5v14"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "briefcase": '<rect width="20" height="14" x="2" y="7" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "youtube": '<path d="M2.5 17a24.12 24.12 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.56 49.56 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24.12 24.12 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.55 49.55 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/>',
    "monitor": '<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    "copy": '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    "paste": '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>',
    "undo": '<path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/>',
    "save": '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/>',
    "switch": '<path d="m17 3 4 4-4 4"/><path d="M3 7h18"/><path d="m7 21-4-4 4-4"/><path d="M21 17H3"/>',
    "folder": '<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2z"/>',
    "terminal": '<path d="m4 17 6-6-6-6"/><path d="M12 19h8"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z"/>',
}

# Pages: (id, icon, label)
CATEGORIES = [
    ("control", "sliders",  "Control"),
    ("web",     "globe",    "Sites"),
    ("keys",    "keyboard", "Shortcuts"),
    ("apps",    "grid",     "Apps"),
]

# Buttons: (page, icon, label, command)
BUTTONS = [
    # ---- control ----
    ("control", "vol-mute",   "Mute",          ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1"]),
    ("control", "vol-on",     "Unmute",     ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"]),
    ("control", "vol-down",   "Volume -",        ["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-5%"]),
    ("control", "vol-up",     "Volume +",        ["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+5%"]),
    ("control", "sun-dim",    "Brightness -",       ["xdotool", "key", "XF86MonBrightnessDown"]),
    ("control", "sun",        "Brightness +",       ["xdotool", "key", "XF86MonBrightnessUp"]),
    ("control", "mic-off",    "Mic mute",    ["pactl", "set-source-mute", "@DEFAULT_SOURCE@", "toggle"]),
    ("control", "play-pause", "Play/Pause",  ["xdotool", "key", "XF86AudioPlay"]),
    ("control", "prev",       "Previous",       ["xdotool", "key", "XF86AudioPrev"]),
    ("control", "next",       "Next",       ["xdotool", "key", "XF86AudioNext"]),

    # ---- sites: built from config.json (see load_config below) ----

    # ---- shortcuts ----
    ("keys", "monitor", "Desktop",    ["xdotool", "key", "super+d"]),
    ("keys", "copy",    "Copy",           ["xdotool", "key", "ctrl+c"]),
    ("keys", "paste",   "Paste",           ["xdotool", "key", "ctrl+v"]),
    ("keys", "undo",    "Undo",         ["xdotool", "key", "ctrl+z"]),
    ("keys", "save",    "Save",           ["xdotool", "key", "ctrl+s"]),
    ("keys", "switch",  "Switch window",  ["xdotool", "key", "alt+Tab"]),

    # ---- apps ----
    ("apps", "folder",   "Files",  ["xdg-open", HOME]),
    ("apps", "terminal", "Terminal", ["x-terminal-emulator"]),
    ("apps", "compass",  "Firefox",  ["firefox"]),
]

def load_config():
    """Read config.json on every request, so edits show up on page refresh."""
    cfg = dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            user = json.load(f)
        if isinstance(user, dict):
            cfg.update(user)
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as e:
        print("config.json problem, using defaults:", e)
    return cfg


def site_buttons(cfg):
    out = []
    sites = cfg.get("sites", [])
    if not isinstance(sites, list):
        return out
    for site in sites:
        if not isinstance(site, dict):
            continue
        url = str(site.get("url", ""))
        if not url.startswith(("http://", "https://")):
            continue  # only web links are allowed
        label = str(site.get("label") or url)
        icon = site.get("icon") if site.get("icon") in ICONS else "link"
        out.append(("web", icon, label, ["xdg-open", url]))
    return out


def all_buttons(cfg):
    return BUTTONS + site_buttons(cfg)


PAGE = """<!DOCTYPE html>
<html lang="en" dir="ltr"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<meta name="mobile-web-app-capable" content="yes">
<meta name="theme-color" content="#121314">
<style>
  *{-webkit-tap-highlight-color:transparent;box-sizing:border-box}
  body{margin:0;min-height:100vh;background:#121314;color:#eceeef;
       font-family:'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif;
       -webkit-user-select:none;user-select:none}

  /* header */
  #top{direction:ltr;display:flex;align-items:center;justify-content:space-between;
       padding:20px 24px 12px}
  #who .hi{font-size:14px;color:#a1a7ad}
  #who .nm{font-size:32px;font-weight:600;color:#f2fffd;margin-top:4px;
           text-shadow:0 0 10px rgba(45,212,191,.7),0 0 28px rgba(45,212,191,.35)}
  #right{text-align:right}
  #clock{font-size:28px;color:#eceeef;font-variant-numeric:tabular-nums}
  #status{display:flex;align-items:center;justify-content:flex-end;
          margin-top:8px;font-size:13px;color:#6c737a}
  #dot{width:8px;height:8px;border-radius:4px;background:#2dd4bf;margin-right:8px}
  #dot.off{background:#c0504d}

  /* tabs */
  #tabs{display:flex;padding:0 20px;border-bottom:1px solid rgba(255,255,255,.08);
        overflow-x:auto}
  .tab{display:flex;align-items:center;height:48px;padding:0 16px;margin-right:4px;
       font-size:16px;font-weight:500;color:#6c737a;white-space:nowrap;
       border-bottom:2px solid transparent;
       transition:color .12s ease}
  .tab .ti{display:flex;margin-right:8px}
  .tab.on{color:#eceeef;border-bottom-color:#2dd4bf}

  /* buttons */
  #grid{display:flex;flex-wrap:wrap;padding:20px 18px 80px}
  .btn{width:calc(25% - 12px);height:128px;margin:6px;
       background:#1a1c1e;border:1px solid rgba(255,255,255,.08);border-radius:16px;
       display:flex;flex-direction:column;align-items:center;justify-content:center;
       color:#a1a7ad;
       transition:transform .12s ease,background-color .12s ease,color .12s ease}
  .btn:active{transform:scale(.96);background:#25282b;color:#2dd4bf}
  .btn .ic{display:flex}
  .btn .nm{margin-top:12px;font-size:16px;font-weight:500;color:#eceeef}
  @media (min-width:900px){.btn{width:calc(20% - 12px)}}

  /* toast */
  #toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);
         background:#25282b;border:1px solid rgba(255,255,255,.08);color:#eceeef;
         padding:8px 20px;border-radius:12px;font-size:16px;
         opacity:0;transition:opacity .15s ease;pointer-events:none}
  #toast.show{opacity:1}

  /* entrance after the intro */
  @keyframes fadeUp{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  #top,#tabs{animation:fadeUp .5s ease 2s both}
  .btn.in{animation:fadeUp .4s ease both}
  body.skip #top,body.skip #tabs,body.skip .btn.in{animation:none}

  /* intro */
  @keyframes letterUp{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
  @keyframes ruleIn{from{transform:scaleX(0)}to{transform:scaleX(1)}}
  @keyframes introOut{from{opacity:1}to{opacity:0}}
  #intro{position:fixed;top:0;right:0;bottom:0;left:0;z-index:50;direction:ltr;
         background:#0d0e0f;display:flex;flex-direction:column;
         align-items:center;justify-content:center;
         animation:introOut .5s ease 2.3s both}
  #intro .hi{font-size:24px;color:#a1a7ad;animation:fadeUp .6s ease .1s both}
  #intro .name{font-size:72px;font-weight:600;margin-top:8px;white-space:nowrap}
  #intro .l{display:inline-block;color:#f2fffd;
            text-shadow:0 0 14px rgba(45,212,191,.85),0 0 40px rgba(45,212,191,.45);
            animation:letterUp .5s cubic-bezier(.2,.7,.2,1) both}
  #intro .rule{width:160px;height:2px;background:#2dd4bf;margin-top:24px;
               animation:ruleIn .6s ease 1.4s both}
</style></head>
<body>

<div id="intro">
  <div class="hi" id="introHi"></div>
  <div class="name" id="introName"></div>
  <div class="rule"></div>
</div>

<div id="top">
  <div id="who"><div class="hi" id="hi"></div><div class="nm" id="myName"></div></div>
  <div id="right">
    <div id="clock"></div>
    <div id="status"><span id="dot"></span><span id="stxt">Connected</span></div>
  </div>
</div>
<div id="tabs"></div>
<div id="grid"></div>
<div id="toast"></div>

<script>
var D = __DATA__;
var cur = D.cats[0].id;
var first = true;
var toastTimer = null;

function svg(name, size) {
  return '<svg viewBox="0 0 24 24" width="' + size + '" height="' + size +
    '" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">' +
    D.icons[name] + '</svg>';
}

function el(tag, cls, txt) {
  var e = document.createElement(tag);
  if (cls) e.className = cls;
  if (txt !== undefined) e.textContent = txt;
  return e;
}

function toast(msg) {
  var t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'show';
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { t.className = ''; }, 700);
}

function fire(b) {
  if (navigator.vibrate) navigator.vibrate(25);
  var r = new XMLHttpRequest();
  r.open('POST', '/press/' + b.i);
  r.send();
  toast(b.name);
}

function makeTab(c) {
  var t = el('div', 'tab' + (c.id === cur ? ' on' : ''));
  var ti = el('span', 'ti');
  ti.innerHTML = svg(c.icon, 18);
  t.appendChild(ti);
  t.appendChild(el('span', '', c.name));
  t.onclick = function () { cur = c.id; draw(); };
  return t;
}

function makeBtn(b, n) {
  var d = el('div', 'btn' + (first ? ' in' : ''));
  if (first) d.style.animationDelay = (2.0 + n * 0.04) + 's';
  var ic = el('div', 'ic');
  ic.innerHTML = svg(b.icon, 40);
  d.appendChild(ic);
  d.appendChild(el('div', 'nm', b.name));
  d.onclick = function () { fire(b); };
  return d;
}

function draw() {
  var tabs = document.getElementById('tabs');
  var grid = document.getElementById('grid');
  tabs.innerHTML = '';
  grid.innerHTML = '';
  for (var i = 0; i < D.cats.length; i++) tabs.appendChild(makeTab(D.cats[i]));
  var n = 0;
  for (var j = 0; j < D.btns.length; j++) {
    if (D.btns[j].cat === cur) { grid.appendChild(makeBtn(D.btns[j], n)); n++; }
  }
  first = false;
}

function tick() {
  var d = new Date();
  var h = d.getHours(), m = d.getMinutes();
  document.getElementById('clock').textContent =
    (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m;
}

function ping() {
  var r = new XMLHttpRequest();
  r.open('GET', '/ping');
  r.timeout = 3000;
  r.onload = function () { setStatus(true); };
  r.onerror = function () { setStatus(false); };
  r.ontimeout = function () { setStatus(false); };
  r.send();
}
function setStatus(ok) {
  document.getElementById('dot').className = ok ? '' : 'off';
  document.getElementById('stxt').textContent = ok ? 'Connected' : 'Offline';
}

/* name: tap it in the header to change it (saved on this tablet) */
function getName() {
  try { var v = localStorage.getItem('deck_name'); if (v) return v; } catch (e) {}
  return D.name;
}
function setName(v) {
  try { localStorage.setItem('deck_name', v); } catch (e) {}
}
function showName() {
  document.getElementById('hi').textContent = D.greeting;
  document.getElementById('myName').textContent = getName();
}
document.getElementById('myName').onclick = function () {
  var v = window.prompt('Your name', getName());
  if (v !== null && v.trim() !== '') { setName(v.trim()); showName(); }
};

/* intro */
var introName = getName();
var iw = document.getElementById('introName');
document.getElementById('introHi').textContent = D.greeting;
iw.style.fontSize = introName.length > 10 ? '48px' : '72px';
var step = Math.min(0.07, 0.6 / introName.length);
for (var k = 0; k < introName.length; k++) {
  var ch = introName.charAt(k);
  var s = el('span', 'l', ch === ' ' ? String.fromCharCode(160) : ch);
  s.style.animationDelay = (0.55 + k * step) + 's';
  iw.appendChild(s);
}
function removeIntro() {
  var i = document.getElementById('intro');
  if (i) i.parentNode.removeChild(i);
}
document.getElementById('intro').onclick = function () {
  document.body.className = 'skip';
  removeIntro();
};
setTimeout(removeIntro, 2900);

showName();
draw();
tick();
setInterval(tick, 1000);
ping();
setInterval(ping, 4000);
</script></body></html>
"""

app = Flask(__name__)


@app.route("/")
def index():
    cats = [{"id": c[0], "icon": c[1], "name": c[2]} for c in CATEGORIES]
    cfg = load_config()
    btns = [{"i": i, "cat": b[0], "icon": b[1], "name": b[2]}
            for i, b in enumerate(all_buttons(cfg))]
    data = {"cats": cats, "btns": btns, "icons": ICONS,
            "name": str(cfg.get("name", "Friend")),
            "greeting": str(cfg.get("greeting", "Hi,"))}
    page = PAGE.replace("__DATA__", json.dumps(data))
    resp = Response(page, mimetype="text/html")
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/ping")
def ping():
    return "ok"


@app.route("/press/<int:i>", methods=["POST"])
def press(i):
    buttons = all_buttons(load_config())
    if i < 0 or i >= len(buttons):
        abort(404)
    subprocess.Popen(buttons[i][3], stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL)
    return "ok"


def my_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    print("\nOpen this address on the tablet:  http://%s:%d\n" % (my_ip(), PORT))
    app.run(host="0.0.0.0", port=PORT)

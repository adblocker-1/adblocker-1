#!/usr/bin/env python3
"""Generate the SVG graphics used in the profile README.

Every graphic is written in a light and a dark variant so the README can
switch between them with <picture> and prefers-color-scheme.

Usage: python3 scripts/build_assets.py
"""

import base64
import re
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
# Vendor logos from theSVG (MIT), selfh.st icons (MailStore, CC BY 4.0) and
# Dashboard Icons (N-able, Apache 2.0). The marks belong to their owners.
# wipeos.png is the WipeOS app icon (a hard drive wiped with a cloth), not a vendor logo.
LOGOS = Path(__file__).resolve().parent / "logos"
# Screenshots and portraits from the projects themselves, embedded as data URIs.
MEDIA = Path(__file__).resolve().parent / "media"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg1": "#0d1117", "bg2": "#111d2e", "panel": "#161b22", "border": "#30363d",
        "grid": "#1f2a37", "text": "#e6edf3", "muted": "#8b949e", "ok": "#3fb950",
        "accent1": "#58a6ff", "accent2": "#3fb950", "chip": "#1c2431", "key": "#21262d",
    },
    "light": {
        "bg1": "#ffffff", "bg2": "#eef4ff", "panel": "#ffffff", "border": "#d0d7de",
        "grid": "#e4e9f0", "text": "#1f2328", "muted": "#59636e", "ok": "#1a7f37",
        "accent1": "#0969da", "accent2": "#1a7f37", "chip": "#f6f8fa", "key": "#eaeef2",
    },
}

CATEGORY_COLORS = {
    "Backup": "#2da44e",
    "Mail": "#e16f24",
    "Security": "#2f81f7",
    "Cloud": "#1b9bd1",
    "Virtualization": "#8250df",
    "Network": "#14a39a",
    "Admin tool": "#bf3989",
}

# Language dot colours, as on GitHub.
LANGUAGES = {"PowerShell": "#5391fe", "C": "#555555"}

PROJECTS = [
    ("Veeam-backup-PRTG", "Backup", "PRTG sensor", "veeam",
     "Job status and repository usage for Veeam Backup & Replication."),
    ("Veeam-Backup365-PRTG", "Backup", "PRTG sensor", "veeam",
     "Job status and object counts for Veeam Backup for Microsoft 365."),
    ("Cove-Data-Protection-PRTG", "Backup", "PRTG sensor", "n-able",
     "Backup status, errors and backup age for N-able Cove Data Protection."),
    ("MailStore-PRTG", "Mail", "PRTG sensor", "mailstore",
     "Archiving profiles and job status for MailStore Server."),
    ("Sophos-Central-PRTG", "Security", "PRTG sensor", "sophos",
     "Endpoints, servers and mobile devices in Sophos Central, with health and alerts."),
    ("entra-Health-Check-PRTG", "Cloud", "PRTG sensor", "intune",
     "Device inventory, compliance and sync status for Microsoft Intune and Entra ID."),
    ("HyperVReplicaHealth-PRTG", "Virtualization", "PRTG push sensor", "hyper-v",
     "Replication health of every Hyper-V virtual machine."),
    ("UnifiController-PRTG", "Network", "PRTG sensor", "ubiquiti",
     "UniFi devices across platforms, via API key or local login."),
    ("Sophos-api-device-migration", "Admin tool", "GUI tool", "sophos",
     "Moves Sophos Central devices between tenants with a few clicks."),
    ("Sophos-Firewall-API-Documentation", "Admin tool", "Export tool", "sophos",
     "Exports a Sophos Firewall configuration to Excel, JSON and XML."),
    ("WipeOS", "Admin tool", "Boot image", "wipeos",
     "Bootable USB stick that securely erases drives and writes a PDF erasure report.", "C"),
]


def svg(width, height, title, body, style=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style>
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .25; }} }}
  .pulse {{ animation: pulse 2s ease-in-out infinite; }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
{style}</style>
{body}
</svg>
"""


def header(t):
    w, h = 1200, 320
    # Heartbeat line inside the status panel.
    px, py, pw = 790, 46, 350
    base = py + 88
    pts, x = [], px + 20
    beat = [(0, 0), (40, 0), (50, -10), (58, 0), (66, 0), (74, 26), (84, -52), (94, 14), (102, 0), (140, 0)]
    while x < px + pw - 20:
        for dx, dy in beat:
            if x + dx <= px + pw - 20:
                pts.append(f"{x + dx},{base + dy}")
        x += 140
    ecg = " ".join(pts)

    rows = [("Backup jobs", "OK"), ("Firewalls", "OK"), ("Replication", "OK")]
    row_svg = ""
    for i, (name, state) in enumerate(rows):
        y = py + 150 + i * 25
        row_svg += f"""
  <circle cx="{px + 26}" cy="{y - 4}" r="4" fill="{t['ok']}" class="pulse" style="animation-delay:{i * .4}s"/>
  <text x="{px + 40}" y="{y}" class="mono" font-size="13" fill="{t['muted']}">{name}</text>
  <text x="{px + pw - 20}" y="{y}" class="mono" font-size="13" fill="{t['ok']}" text-anchor="end" font-weight="600">{state}</text>"""

    chips = ["8 PRTG sensors", "3 admin tools", "1 Linux suite", "1 browser game"]
    chip_svg, cx = "", 64
    for c in chips:
        cw = 22 + len(c) * 8.2
        chip_svg += f"""
  <rect x="{cx}" y="226" width="{cw:.0f}" height="34" rx="17" fill="{t['chip']}" stroke="{t['border']}"/>
  <text x="{cx + cw / 2:.0f}" y="248" class="mono" font-size="14" fill="{t['text']}" text-anchor="middle">{c}</text>"""
        cx += cw + 12

    body = f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg2']}"/>
  </linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['accent1']}"/><stop offset="1" stop-color="{t['accent2']}"/>
  </linearGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{t['grid']}" stroke-width="1"/>
  </pattern>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <rect width="{w}" height="{h}" fill="url(#grid)" opacity=".6"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{t['border']}"/>

<rect x="64" y="52" width="250" height="30" rx="15" fill="{t['chip']}" stroke="{t['border']}"/>
<circle cx="84" cy="67" r="5" fill="{t['ok']}" class="pulse"/>
<text x="98" y="72" class="mono" font-size="12" fill="{t['ok']}" letter-spacing="1.5" font-weight="600">ALL SYSTEMS OPERATIONAL</text>

<text x="62" y="152" class="sans" font-size="58" font-weight="700" fill="{t['text']}">Hi, I'm <tspan fill="url(#name)">Adblocker</tspan></text>
<text x="64" y="196" class="sans" font-size="22" fill="{t['muted']}">Systems Engineer  ·  Monitoring  ·  PowerShell Automation</text>
{chip_svg}

<rect x="{px}" y="{py}" width="{pw}" height="{h - 2 * py}" rx="14" fill="{t['panel']}" stroke="{t['border']}"/>
<circle cx="{px + 22}" cy="{py + 22}" r="5" fill="#ff5f57"/>
<circle cx="{px + 38}" cy="{py + 22}" r="5" fill="#febc2e"/>
<circle cx="{px + 54}" cy="{py + 22}" r="5" fill="#28c840"/>
<text x="{px + pw - 20}" y="{py + 27}" class="mono" font-size="12" fill="{t['muted']}" text-anchor="end">prtg://uptime</text>
<line x1="{px}" y1="{py + 42}" x2="{px + pw}" y2="{py + 42}" stroke="{t['border']}"/>
<polyline points="{ecg}" fill="none" stroke="{t['grid']}" stroke-width="2.5" stroke-linejoin="round"/>
<polyline points="{ecg}" fill="none" stroke="{t['ok']}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" class="ecg"/>
<line x1="{px + 20}" y1="{py + 120}" x2="{px + pw - 20}" y2="{py + 120}" stroke="{t['border']}" stroke-dasharray="3 4"/>
{row_svg}"""
    style = """  .ecg { stroke-dasharray: 380 1200; animation: ecg 3.2s linear infinite; }
  @keyframes ecg { from { stroke-dashoffset: 1200; } to { stroke-dashoffset: -380; } }
"""
    return svg(w, h, "Hi, I'm Adblocker: Systems Engineer, Monitoring, PowerShell Automation", body, style)


def logo_tile(t, stem, x, y, size, color):
    """Vendor logo from scripts/logos/<stem>.svg on a white tile.

    Without a logo file the tile shows the vendor's initial instead, so a
    logo can be added later by dropping the SVG in and re-running the script.
    A <stem>.png is an app icon that brings its own tile: it is embedded as
    is, without the white tile, and drawn a little larger so its artwork can
    reach past the tile's edge.
    """
    png = LOGOS / f"{stem}.png"
    if png.exists():
        data = base64.b64encode(png.read_bytes()).decode()
        grow = 18
        return (f'<image x="{x - grow / 2}" y="{y - grow / 2}" width="{size + grow}" height="{size + grow}" '
                f'href="data:image/png;base64,{data}"/>')
    tile = f'<rect x="{x + .5}" y="{y + .5}" width="{size - 1}" height="{size - 1}" rx="12" fill="#ffffff" stroke="{t["border"]}"/>'
    src = LOGOS / f"{stem}.svg"
    if not src.exists():
        return tile + (f'\n<text x="{x + size / 2:.0f}" y="{y + size / 2 + 9:.0f}" class="sans" font-size="26" '
                       f'font-weight="700" fill="{color}" text-anchor="middle">{stem[0].upper()}</text>')
    # Less padding at the sides, so wide wordmarks get more room than square icons.
    px, py = 5, 8
    logo = re.sub(r"<\?xml[^>]*>|<title>.*?</title>", "", src.read_text(), flags=re.S).strip()
    # Drop the logo's own size and place it inside the tile; the viewBox keeps it in proportion.
    logo = re.sub(r"<svg\b[^>]*>", lambda m: re.sub(r'\s(width|height|id|role)="[^"]*"', "", m.group(0))[:-1]
                  + f' x="{x + px}" y="{y + py}" width="{size - 2 * px}" height="{size - 2 * py}">', logo, count=1)
    return f"{tile}\n{logo}"


def card(t, name, category, kind, logo, desc, delay, lang="PowerShell"):
    w, h = 460, 156
    color = CATEGORY_COLORS[category]
    # Narrowest width that keeps the line count, so the lines come out balanced.
    n = len(wrap(desc, 54))
    lines = wrap(desc, min(c for c in range(20, 55) if len(wrap(desc, c)) == n))[:2]
    desc_svg = "".join(
        f'\n  <text x="24" y="{92 + i * 21}" class="sans" font-size="14" fill="{t["muted"]}">{escape(l)}</text>'
        for i, l in enumerate(lines)
    )
    body = f"""<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t['panel']}" stroke="{t['border']}"/>
<rect x="24" y="20" width="{len(category) * 7.6 + 20:.0f}" height="22" rx="11" fill="{color}" fill-opacity=".14"/>
<text x="{24 + (len(category) * 7.6 + 20) / 2:.0f}" y="35" class="sans" font-size="11.5" font-weight="600" fill="{color}" text-anchor="middle" letter-spacing=".6">{category.upper()}</text>
{logo_tile(t, logo, w - 76, 20, 52, color) if logo else f'<circle cx="{w - 30}" cy="31" r="5" fill="{t["ok"]}" class="pulse" style="animation-delay:{delay:.1f}s"/>'}
<text x="24" y="68" class="sans" font-size="19" font-weight="700" fill="{t['accent1']}">{escape(name)}</text>{desc_svg}
<circle cx="30" cy="{h - 22}" r="6" fill="{LANGUAGES[lang]}"/>
<text x="43" y="{h - 17}" class="sans" font-size="13" fill="{t['muted']}">{lang}</text>
<text x="{w - 24}" y="{h - 17}" class="mono" font-size="12" fill="{t['muted']}" text-anchor="end">{escape(kind)}</text>"""
    if logo:
        # The logo takes the top corner, so the status light moves next to the sensor type.
        body += f'''
<circle cx="{w - 34 - len(kind) * 7.2:.0f}" cy="{h - 21}" r="4" fill="{t['ok']}" class="pulse" style="animation-delay:{delay:.1f}s"/>'''
    return svg(w, h, f"{name}: {desc}", body)


def spotlight(t):
    w, h = 1200, 300
    keys = ""
    kx, ky, ks, gap = 690, 74, 46, 10
    for r in range(3):
        for c in range(5):
            i = r * 5 + c
            x, y = kx + c * (ks + gap), ky + r * (ks + gap)
            keys += f'\n  <rect x="{x}" y="{y}" width="{ks}" height="{ks}" rx="9" fill="{t["key"]}" stroke="{t["border"]}"/>'
            keys += (f'\n  <rect x="{x + 3}" y="{y + 3}" width="{ks - 6}" height="{ks - 6}" rx="7" '
                     f'fill="{t["accent1"]}" class="key" style="animation-delay:{(i * 7 % 15) * .25:.2f}s"/>')

    faders = ""
    fx0 = 1000
    for i, (label, lvl) in enumerate([("PERS", 0), ("STRM", 1), ("CHAT", 2)]):
        fx = fx0 + i * 56
        faders += f"""
  <rect x="{fx + 14}" y="74" width="8" height="150" rx="4" fill="{t['key']}" stroke="{t['border']}"/>
  <rect x="{fx + 14}" y="74" width="8" height="150" rx="4" fill="{t['ok']}" class="meter m{lvl}"/>
  <rect x="{fx}" y="130" width="36" height="16" rx="4" fill="{t['text']}" class="fader f{lvl}"/>
  <text x="{fx + 18}" y="250" class="mono" font-size="11" fill="{t['muted']}" text-anchor="middle">{label}</text>"""

    body = f"""<defs>
  <linearGradient id="sbg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg2']}"/>
  </linearGradient>
  <linearGradient id="sname" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['accent1']}"/><stop offset="1" stop-color="{t['accent2']}"/>
  </linearGradient>
</defs>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="url(#sbg)" stroke="{t['border']}"/>
<text x="64" y="72" class="mono" font-size="14" font-weight="600" fill="{t['ok']}" letter-spacing="2">OPEN SOURCE · LINUX</text>
<text x="62" y="128" class="sans" font-size="50" font-weight="700" fill="url(#sname)">FreeStream</text>
<text x="64" y="166" class="sans" font-size="22" fill="{t['text']}">Stream Deck and Wave Link for Linux</text>
<text x="64" y="208" class="sans" font-size="16.5" fill="{t['muted']}"><tspan font-weight="700" fill="{t['text']}">FreeDeck</tspan>  runs every Stream Deck with your original profiles</text>
<text x="64" y="236" class="sans" font-size="16.5" fill="{t['muted']}"><tspan font-weight="700" fill="{t['text']}">FreeWave</tspan>  PipeWire mixer with Personal, Stream and Chat mixes</text>
<text x="64" y="266" class="mono" font-size="14" fill="{t['muted']}">Python  ·  PipeWire  ·  Debian &amp; Ubuntu</text>
<rect x="672" y="56" width="298" height="190" rx="16" fill="{t['panel']}" stroke="{t['border']}"/>{keys}
<text x="821" y="268" class="mono" font-size="11" fill="{t['muted']}" text-anchor="middle">FreeDeck</text>
<rect x="990" y="56" width="178" height="210" rx="16" fill="{t['panel']}" stroke="{t['border']}"/>{faders}"""
    style = """  .key { opacity: 0; animation: key 3.75s ease-in-out infinite; }
  @keyframes key { 0%, 70%, 100% { opacity: 0; } 8%, 20% { opacity: .9; } }
  .meter { transform-box: fill-box; transform-origin: bottom; animation: meter 1.4s ease-in-out infinite alternate; }
  .m1 { animation-duration: 1.1s; } .m2 { animation-duration: 1.7s; }
  @keyframes meter { from { transform: scaleY(.25); } to { transform: scaleY(.85); } }
  .fader { animation: fader 6s ease-in-out infinite alternate; }
  .f1 { animation-duration: 7.5s; animation-delay: -2s; } .f2 { animation-duration: 5s; animation-delay: -4s; }
  @keyframes fader { from { transform: translateY(-40px); } to { transform: translateY(50px); } }
"""
    return svg(w, h, "FreeStream: Stream Deck and Wave Link for Linux", body, style)


def spacer():
    """Empty card-sized image that fills the second column of an odd row,
    so the last card lines up on the left instead of being centred."""
    return '<svg xmlns="http://www.w3.org/2000/svg" width="460" height="156" viewBox="0 0 460 156"/>\n'


def media(name, mime="image/webp"):
    """A file from scripts/media as a data URI (SVGs shown through <img> cannot load other files)."""
    data = base64.b64encode((MEDIA / name).read_bytes()).decode()
    return f"data:{mime};base64,{data}"


KUMO_MAPS = ["Mountain Valley", "Cherry Grove", "Tokyo", "Midori Jungle", "Suna Desert", "Snow Island"]
KUMO_STAY = 3.5  # seconds each map is on screen


def kumo():
    """Animated banner for Kumo Royale: a tour of its maps. One file for both themes, it brings its own background."""
    w, h, night, gold = 1200, 400, "#0b0f16", "#ffc23d"
    n = len(KUMO_MAPS)
    cycle = n * KUMO_STAY
    fade = .6  # seconds of overlap between two maps
    shown, gone = 100 / n, 100 / n + 100 * fade / cycle

    scenes = names = bars = ""
    for i, name in enumerate(KUMO_MAPS):
        turn = f'style="animation-delay:{i * KUMO_STAY - fade:.1f}s"'
        # The next map fades in on top of the current one; at the end of the round the last map fades out above the first.
        first = " first" if i == 0 else " last" if i == n - 1 else ""
        stem = name.lower().replace(" ", "-")
        scenes += f"""
<g class="map{first}" {turn}><image class="zoom" {turn} href="{media(f'kumo-{stem}.webp')}" width="{w}" height="{h}"/></g>"""
        names += f"""
<text class="name{first} khead" {turn} x="1144" y="336" font-size="46" fill="#fff" text-anchor="end">{name}</text>"""
        x = 1150 - (n - i) * 52
        bars += f"""
<rect x="{x}" y="354" width="46" height="6" fill="#fff" opacity=".35"/><rect class="bar" {turn} x="{x}" y="354" width="46" height="6" fill="{gold}"/>"""

    body = f"""<defs>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  <clipPath id="button"><rect width="370" height="60"/></clipPath>
  <linearGradient id="left"><stop offset="0" stop-color="{night}" stop-opacity=".96"/><stop offset=".34" stop-color="{night}" stop-opacity=".66"/><stop offset=".54" stop-color="{night}" stop-opacity="0"/></linearGradient>
  <linearGradient id="floor" x2="0" y2="1"><stop offset=".7" stop-color="{night}" stop-opacity="0"/><stop offset="1" stop-color="{night}" stop-opacity=".8"/></linearGradient>
</defs>
<g clip-path="url(#card)">
<rect width="{w}" height="{h}" fill="{night}"/>{scenes}
<rect width="{w}" height="{h}" fill="url(#left)"/>
<rect width="{w}" height="{h}" fill="url(#floor)"/>{names}{bars}
<g transform="translate(56 44) scale(.95)">
  <path class="wing" fill="#fff" d="M0 5 28 14 35 32 9 17ZM10 22 31 33 36 42 17 31Z"/>
  <path class="wing wing-r" fill="#fff" d="M76 5 48 14 41 32 67 17ZM66 22 45 33 40 42 59 31Z"/>
  <path fill="{gold}" d="M38 0 45 12 38 29 31 12Z"/>
</g>
<text class="khead" x="144" y="74" font-size="24" fill="{gold}">Free · in your browser</text>
<text class="khead" x="52" y="178" font-size="84" fill="#fff">Kumo Royale</text>
<text class="ktext" x="56" y="226" font-size="22" fill="#d5dbe0">{n} maps · Solo, Duo, Squad · up to 100 players</text>
<g transform="translate(56 268)">
  <rect width="370" height="60" fill="{gold}"/>
  <g clip-path="url(#button)"><path class="gleam" d="M-90 0h46l-24 60h-46z" fill="#fff" opacity=".6"/></g>
  <text class="khead" x="20" y="40" font-size="28" fill="#14100a">Play now</text>
  <text class="ktext" x="326" y="38" font-size="19" fill="#14100a" text-anchor="end">kumo-royale.com</text>
  <text class="khead arrow" x="338" y="40" font-size="30" fill="#14100a">›</text>
</g>
</g>"""
    style = f"""  @font-face {{ font-family: KumoHead; src: url({media("kumo-head.woff2", "font/woff2")}) format("woff2"); }}
  @font-face {{ font-family: KumoText; src: url({media("kumo-text.woff2", "font/woff2")}) format("woff2"); }}
  .khead {{ font-family: KumoHead, "Arial Narrow", sans-serif; font-weight: 700; }}
  .ktext {{ font-family: KumoText, "Segoe UI", sans-serif; font-weight: 600; }}
  .map {{ opacity: 0; animation: map {cycle}s linear infinite; }}
  @keyframes map {{ 0% {{ opacity: 0; }} {gone - shown:.1f}%, {gone:.1f}% {{ opacity: 1; }} {gone + .1:.1f}%, 100% {{ opacity: 0; }} }}
  .map.first {{ animation-name: map-first; }}
  @keyframes map-first {{ 0%, {gone:.1f}% {{ opacity: 1; }} {gone + .1:.1f}%, 100% {{ opacity: 0; }} }}
  .map.last {{ animation-name: map-last; }}
  @keyframes map-last {{ 0% {{ opacity: 0; }} {gone - shown:.1f}%, {shown:.1f}% {{ opacity: 1; }} {gone:.1f}%, 100% {{ opacity: 0; }} }}
  .name {{ opacity: 0; animation: name {cycle}s linear infinite; }}
  @keyframes name {{ 0% {{ opacity: 0; }} {gone - shown:.1f}%, {shown - 1.5:.1f}% {{ opacity: 1; }} {shown:.1f}%, 100% {{ opacity: 0; }} }}
  .zoom {{ transform-origin: 850px 200px; animation: zoom {cycle}s linear infinite; }}
  @keyframes zoom {{ 0% {{ transform: scale(1); }} {gone + .1:.1f}%, 100% {{ transform: scale(1.12); }} }}
  .bar {{ transform-box: fill-box; transform-origin: 0 50%; transform: scaleX(0); animation: bar {cycle}s linear infinite; }}
  @keyframes bar {{ 0% {{ transform: scaleX(0); }} {shown:.1f}%, {gone - 1:.1f}% {{ transform: scaleX(1); }} {gone - .9:.1f}%, 100% {{ transform: scaleX(0); }} }}
  .wing {{ transform-origin: 38px 30px; animation: wing 3.5s ease-in-out infinite; }}
  .wing-r {{ animation-name: wing-r; }}
  @keyframes wing {{ 50% {{ transform: rotate(8deg); }} }}
  @keyframes wing-r {{ 50% {{ transform: rotate(-8deg); }} }}
  .gleam {{ animation: gleam 5s ease-in-out 1s infinite; }}
  @keyframes gleam {{ 0% {{ transform: none; }} 30%, 100% {{ transform: translateX(560px); }} }}
  .arrow {{ animation: arrow 1.4s ease-in-out infinite; }}
  @keyframes arrow {{ 50% {{ transform: translateX(6px); }} }}
  @media (prefers-reduced-motion: reduce) {{ .first {{ opacity: 1; }} }}
"""
    return svg(w, h, "Kumo Royale: free anime battle royale in your browser", body, style)


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "spacer.svg").write_text(spacer())
    (OUT / "kumo-royale.svg").write_text(kumo())
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t))
        (OUT / f"freestream-{theme}.svg").write_text(spotlight(t))
        for i, project in enumerate(PROJECTS):
            (OUT / f"card-{project[0].lower()}-{theme}.svg").write_text(card(t, *project[:5], i * .3, *project[5:]))
    print(f"Wrote {len(list(OUT.glob('*.svg')))} SVGs to {OUT}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate the animated "Claude Wrapped 2026" card for the profile README.

GitHub shows README images without JavaScript, so the card can't be swiped.
Instead it plays like a story: each slide is shown for a few seconds, with
progress bars at the top, and the summary slide stays put for anyone who has
reduced motion turned on.

Usage: python3 scripts/build_wrapped.py
"""

import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "claude-wrapped-2026.svg"

W, H = 1200, 500
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
OR, CO, PK, BU, INK, CR = "#e5603a", "#2b3fd4", "#ff9cc2", "#ffd84a", "#16120f", "#fff4e6"
SECONDS = 4  # per slide
PAD = 64


def text(x, y, s, size, fill, weight=900, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def lines(x, y, rows, size, fill, weight=900, gap=1.05):
    return "".join(text(x, y + i * size * gap, r, size, fill, weight) for i, r in enumerate(rows))


def asterisk(cx, cy, r):
    out, cols = "", [INK, CR, BU]
    for i in range(12):
        length = r if i % 2 == 0 else r * 0.72
        out += (f'<rect x="{cx - r * .09:.1f}" y="{cy - length:.1f}" width="{r * .18:.1f}" '
                f'height="{length - r * .14:.1f}" rx="{r * .09:.1f}" fill="{cols[i % 3]}" '
                f'transform="rotate({i * 30} {cx} {cy})"/>')
    return out + f'<circle cx="{cx}" cy="{cy}" r="{r * .2:.1f}" fill="{INK}"/>'


def slide_intro():
    return (f'<rect width="{W}" height="{H}" fill="{OR}"/>'
            + lines(PAD, 190, ["My Claude", "Wrapped 2026"], 84, INK)
            + text(PAD, 380, "Five months of building with Claude.", 32, INK, 600)
            + f'<g class="spin">{asterisk(940, 270, 170)}</g>')


def slide_sessions():
    return (f'<rect width="{W}" height="{H}" fill="{INK}"/>'
            + text(PAD - 8, 380, "16", 300, BU, extra=' letter-spacing="-12"')
            + lines(520, 220, ["Claude Code", "sessions"], 64, CR)
            + text(520, 360, "plus 7 artifacts and 13 public repos.", 32, CR, 600)
            + text(520, 405, "First one: 3 July, a Sophos Central sensor.", 28, CR, 500, extra=' opacity=".8"'))


def slide_genre():
    repos = 13
    blocks = ""
    bw, bh, gap, x0, y0 = 96, 96, 14, 620, 110
    for i in range(repos):
        col, row = i % 5, i // 5
        on = i < 8
        blocks += (f'<rect x="{x0 + col * (bw + gap)}" y="{y0 + row * (bh + gap)}" width="{bw}" '
                   f'height="{bh}" rx="10" fill="{BU if on else CR}" opacity="{1 if on else .22}"/>')
    blocks += text(x0 + 3 * (bw + gap) + 4, y0 + 2 * (bh + gap) + 70, "8 / 13", 44, BU)
    return (f'<rect width="{W}" height="{H}" fill="{CO}"/>'
            + text(PAD, 150, "Top genre", 36, CR, 600)
            + lines(PAD, 235, ["PRTG", "monitoring"], 76, CR)
            + text(PAD, 400, "8 of 13 repos end in -PRTG.", 32, CR, 600)
            + blocks)


def slide_artists():
    rows = [("Sophos", 7), ("Veeam", 4), ("WipeOS", 4), ("Cove", 2), ("Tape drives", 2)]
    out = f'<rect width="{W}" height="{H}" fill="{PK}"/>' + lines(PAD, 190, ["Top", "artists"], 84, INK)
    out += text(PAD, 380, "Mentions across sessions,", 28, INK, 600)
    out += text(PAD, 418, "repos and artifacts.", 28, INK, 600)
    x0, y0, step, maxw = 520, 74, 74, 560
    for i, (name, n) in enumerate(rows):
        y = y0 + i * step
        out += text(x0, y + 34, str(i + 1), 44, INK)
        out += text(x0 + 52, y + 22, name, 32, INK)
        out += f'<rect x="{x0 + 52}" y="{y + 34}" width="{maxw * n / 7:.0f}" height="14" rx="7" fill="{INK}"/>'
        out += text(x0 + 52 + maxw * n / 7 + 14, y + 47, str(n), 26, INK, 700)
    return out


def slide_months():
    data = [("Jul", 8), ("Aug", 0), ("Sep", 2), ("Oct", 3), ("Nov", 2), ("Dec", 1)]
    out = f'<rect width="{W}" height="{H}" fill="{BU}"/>' + lines(PAD, 170, ["July was", "peak season"], 72, INK)
    out += text(PAD, 360, "8 sessions in one month.", 32, INK, 600)
    out += text(PAD, 402, "August: not a single one.", 32, INK, 600)
    x0, base, bw, gap, top = 640, 410, 66, 20, 110
    for i, (m, v) in enumerate(data):
        x = x0 + i * (bw + gap)
        h = max(6, (base - top - 40) * v / 8)
        out += f'<rect x="{x}" y="{base - h:.0f}" width="{bw}" height="{h:.0f}" rx="6" fill="{OR if v == 8 else INK}"/>'
        out += text(x + bw / 2, base - h - 12, str(v), 30, INK, anchor="middle")
        out += text(x + bw / 2, base + 42, m, 26, INK, 700, anchor="middle")
    out += f'<rect x="{x0 - 10}" y="{base}" width="{6 * (bw + gap)}" height="4" fill="{INK}"/>'
    return out


def slide_hours():
    hours = [23.27, 15.5, 21.22, 23.83, 9.65, 13.5, 15.35, 14.95, 18.47, 13.58,
             19.33, 21.47, 20.8, 20.73, 12.58, 20.55]
    cx, cy, r = 930, 250, 175
    out = f'<rect width="{W}" height="{H}" fill="{INK}"/>' + lines(PAD, 170, ["After-hours", "coder"], 84, OR)
    out += text(PAD, 340, "9 of 16 sessions started", 32, CR, 600)
    out += text(PAD, 382, "after 6 pm. Favourite hour: 8 pm.", 32, CR, 600)
    a18 = 18 / 24 * 2 * math.pi
    out += (f'<path d="M{cx} {cy} L{cx + r * math.sin(a18):.1f} {cy - r * math.cos(a18):.1f} '
            f'A{r} {r} 0 0 1 {cx} {cy - r} Z" fill="{OR}" opacity=".22"/>')
    out += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CR}" stroke-opacity=".35" stroke-width="3"/>'
    for h, lab in [(0, "0"), (6, "6"), (12, "12"), (18, "18")]:
        a = h / 24 * 2 * math.pi
        out += text(f"{cx + (r - 52) * math.sin(a):.0f}", f"{cy - (r - 52) * math.cos(a) + 10:.0f}",
                    lab, 26, CR, 700, anchor="middle")
    seen = {}
    for h in hours:
        k = round(h * 2)
        seen[k] = seen.get(k, 0) + 1
        rr = r - (seen[k] - 1) * 20
        a = h / 24 * 2 * math.pi
        out += (f'<circle cx="{cx + rr * math.sin(a):.1f}" cy="{cy - rr * math.cos(a):.1f}" r="10" '
                f'fill="{OR if h >= 18 else BU}" stroke="{INK}" stroke-width="3"/>')
    return out


def slide_summary():
    stats = [("Top genre", "PRTG monitoring"), ("Top artist", "Sophos"), ("Sessions", "16"),
             ("Favourite hour", "8 pm"), ("Peak month", "July"), ("Games built", "3")]
    out = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    out += text(PAD, 130, "My Claude type", 32, CR, 600)
    out += lines(PAD, 215, ["The sensor", "whisperer"], 76, OR)
    out += text(PAD, 400, "claude.ai  ·  2026", 28, CR, 600, extra=' opacity=".75"')
    x0, y0, cw, rh = 590, 70, 270, 128
    out += f'<rect x="{x0 - 34}" y="{y0 - 30}" width="{2 * cw + 60}" height="{3 * rh + 40}" rx="16" fill="{CR}"/>'
    for i, (k, v) in enumerate(stats):
        x, y = x0 + (i % 2) * cw, y0 + (i // 2) * rh
        out += f'<rect x="{x}" y="{y}" width="{cw - 30}" height="4" fill="{INK}"/>'
        out += text(x, y + 40, k, 24, INK, 600)
        out += text(x, y + 84, v, 36 if len(v) < 12 else 30, INK)
    return out


SLIDES = [slide_intro, slide_sessions, slide_genre, slide_artists, slide_months, slide_hours, slide_summary]


def build():
    n = len(SLIDES)
    total = n * SECONDS
    share = 100 / n
    fade = 1.2  # percent of the cycle used for the cross-fade

    css = [f"text {{ font-family: {SANS}; }}",
           f".s {{ opacity: 0; animation: show {total}s linear infinite backwards; }}",
           f"@keyframes show {{ 0% {{ opacity: 0; }} {fade}% {{ opacity: 1; }} {share:.3f}% {{ opacity: 1; }} "
           f"{share + fade:.3f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}",
           ".spin { transform-box: view-box; transform-origin: 940px 270px; animation: spin 30s linear infinite; }",
           "@keyframes spin { to { transform: rotate(360deg); } }"]
    bars, slides = "", ""
    bw = (W - 2 * PAD - (n - 1) * 8) / n
    for i, f in enumerate(SLIDES):
        start, end = i * share, (i + 1) * share
        css.append(f".s{i} {{ animation-delay: {i * SECONDS}s; }}")
        # Fill each progress bar during its slide, keep it full afterwards, reset at the loop.
        css.append(f"@keyframes b{i} {{ 0% {{ transform: scaleX(0); }} {start:.3f}% {{ transform: scaleX(0); }} "
                   f"{end:.3f}% {{ transform: scaleX(1); }} 99.9% {{ transform: scaleX(1); }} 100% {{ transform: scaleX(0); }} }}")
        css.append(f".b{i} {{ transform-box: fill-box; transform-origin: left; animation: b{i} {total}s linear infinite; }}")
        x = PAD + i * (bw + 8)
        bars += (f'<rect x="{x:.1f}" y="26" width="{bw:.1f}" height="6" rx="3" fill="#7f7f7f" opacity=".45"/>'
                 f'<rect class="b{i}" x="{x:.1f}" y="26" width="{bw:.1f}" height="6" rx="3" fill="{CR}" stroke="{INK}" stroke-width="1.5"/>')
        slides += f'<g class="s s{i}">{f()}</g>\n'
    last = n - 1
    css.append("@media (prefers-reduced-motion: reduce) { * { animation: none !important; } "
               f".s {{ opacity: 0; }} .s{last} {{ opacity: 1; }} }}")
    style = "\n  ".join(css)
    title = ("My Claude Wrapped 2026: 16 Claude Code sessions, 7 artifacts, 13 repos. Top genre PRTG monitoring, "
             "top artist Sophos, peak month July, favourite hour 8 pm. Claude type: the sensor whisperer.")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style>
  {style}
</style>
<defs><clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>
<g clip-path="url(#frame)">
{slides}{bars}
</g>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    build()

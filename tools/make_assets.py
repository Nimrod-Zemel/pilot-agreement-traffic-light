#!/usr/bin/env python3
"""Draw the README images and the plugin icon: the header, one strip per part, the social preview, the icon.

    python3 tools/make_assets.py

Writes the SVG sources to assets/src/ and, when `rsvg-convert` is installed,
renders them to PNG in assets/ (the icon goes to .claude-plugin/). The README
shows the PNG files, so they look the same on every machine. The drawings are
original to this repository and are made of plain shapes and text, nothing
traced or imported.

The words inside the pictures are the invented example of the documentation,
Claimly and Acme Insurance, and the counts in them are the counts the engine
gives for it. tests/test_repo.py compares both.

Needs, for the PNG step only: `rsvg-convert` (librsvg) and the Inter typeface
(SIL Open Font License 1.1) installed on the machine. Neither is shipped here.
Nothing in the skill depends on this script.

The drawing helpers and the two palettes are carried over from
american-business-playbook and grants-inkind-support-IL, by the same author.
"""

import os
import shutil
import subprocess
import sys

import _paths

OUT = os.path.join(_paths.REPO, "assets")
SRC = os.path.join(OUT, "src")
LQ, RQ = chr(0x201C), chr(0x201D)

RED, AMBER, GREEN = "#E5534B", "#F2B134", "#3FB27F"

DARK = {
    "name": "dark",
    "bg1": "#0E1830", "bg2": "#18284D",
    "ink": "#F7F4EC", "muted": "#93A3C4",
    "card": "#F7F4EC", "card_opacity": "0.06", "stroke_opacity": "0.55",
}
LIGHT = {
    "name": "light",
    "bg1": "#F7F4EC", "bg2": "#EFEADD",
    "ink": "#14213D", "muted": "#5C6B8A",
    "card": "#FFFFFF", "card_opacity": "0.9", "stroke_opacity": "0.55",
}

FONT = "Inter, 'Inter Display', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
DISPLAY = "'Inter Display', Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'DejaVu Sans Mono', Menlo, Consolas, monospace"


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(width, height, p):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">\n'
        "<defs>\n"
        '  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">\n'
        '    <stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/>\n'
        "  </linearGradient>\n"
        '  <marker id="arrow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">\n'
        '    <path d="M1 1 L11 6 L1 11" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        "  </marker>\n"
        "</defs>\n"
        '<rect width="{w}" height="{h}" fill="url(#bg)"/>\n'
    ).format(w=width, h=height, bg1=p["bg1"], bg2=p["bg2"], ink=p["ink"])


def text(x, y, content, p, size=24, weight=400, fill=None, opacity=1.0, anchor="start", family=FONT, spacing=0):
    return (
        '<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        'fill-opacity="{opacity}" text-anchor="{anchor}" letter-spacing="{spacing}">{content}</text>\n'
    ).format(x=x, y=y, family=family, size=size, weight=weight, fill=fill or p["ink"], opacity=opacity,
             anchor=anchor, spacing=spacing, content=esc(content))


def card(x, y, w, h, p, radius=18):
    return (
        '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{card}" fill-opacity="{co}" '
        'stroke="{ink}" stroke-opacity="{so}" stroke-width="2"/>\n'
    ).format(x=x, y=y, w=w, h=h, r=radius, card=p["card"], co=p["card_opacity"], ink=p["ink"], so=p["stroke_opacity"])


def bubble(x, y, w, h, p, tail="left", radius=22):
    """A speech bubble drawn as one outline: a rounded card with a tail under one corner."""
    r = radius
    if tail == "left":
        near, tip, far = x + 66, x + 30, x + 38
    else:
        near, tip, far = x + w - 38, x + w - 30, x + w - 66
    d = (
        "M{x1} {y} H{x2} A{r} {r} 0 0 1 {xr} {y1} V{y2} A{r} {r} 0 0 1 {x2} {yb} "
        "H{near} L{tip} {yt} L{far} {yb} H{x1} A{r} {r} 0 0 1 {x} {y2} V{y1} A{r} {r} 0 0 1 {x1} {y} Z"
    ).format(x=x, y=y, r=r, x1=x + r, x2=x + w - r, xr=x + w, y1=y + r, y2=y + h - r, yb=y + h, yt=y + h + 26,
             near=near, tip=tip, far=far)
    return (
        '<path d="{d}" fill="{card}" fill-opacity="{co}" stroke="{ink}" stroke-opacity="{so}" stroke-width="2" '
        'stroke-linejoin="round"/>\n'
    ).format(d=d, card=p["card"], co=p["card_opacity"], ink=p["ink"], so=p["stroke_opacity"])


def bar(x, y, w, p, opacity=0.38, height=10):
    return '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{ink}" fill-opacity="{o}"/>\n'.format(
        x=x, y=y, w=w, h=height, ink=p["ink"], o=opacity)


def dot(cx, cy, r, color, opacity=1.0):
    return '<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" fill-opacity="{o}"/>\n'.format(cx=cx, cy=cy, r=r, c=color, o=opacity)


def ask(cx, cy, color, p):
    """A small round question mark: one ask."""
    return dot(cx, cy, 15, color) + text(cx, cy + 7, "?", p, size=20, weight=800, fill="#FFFFFF", anchor="middle")


def arrow(x1, y1, x2, y2, p, dashed=False):
    dash = ' stroke-dasharray="3 9"' if dashed else ""
    return (
        '<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" stroke-opacity="0.8" stroke-width="2.5" '
        'stroke-linecap="round"{dash} marker-end="url(#arrow)"/>\n'
    ).format(x1=x1, y1=y1, x2=x2, y2=y2, ink=p["ink"], dash=dash)


def tick(cx, cy, p):
    return dot(cx, cy, 15, GREEN) + (
        '<path d="M{a} {b} l5 6 l10 -12" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" '
        'stroke-linejoin="round"/>\n'
    ).format(a=cx - 7, b=cy + 1)


def cross(cx, cy, p):
    return dot(cx, cy, 15, RED) + (
        '<path d="M{a} {b} l10 10 M{c} {b} l-10 10" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>\n'
    ).format(a=cx - 5, b=cy - 5, c=cx + 5)


def pill(x, y, w, label, color, p, size=18):
    """A small rounded label in one color."""
    return (
        '<rect x="{x}" y="{y}" width="{w}" height="36" rx="18" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="2"/>\n'.format(x=x, y=y, w=w, c=color)
        + text(x + w / 2.0, y + 24, label, p, size=size, weight=700, anchor="middle")
    )


def unknown(cx, cy, p):
    return ask(cx, cy, AMBER, p)


def said(words):
    """A line somebody said, in curly quotes."""
    return LQ + words + RQ


WHITE = "#B8C2D8"


def ring(cx, cy, r, p):
    """A hollow dot: a clause with no color."""
    return '<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-opacity="0.7" stroke-width="2.5"/>\n'.format(
        cx=cx, cy=cy, r=r, ink=p["ink"])


def light(cx, cy, r, color, p):
    return ring(cx, cy, r, p) if color is None else dot(cx, cy, r, color)


# --------------------------------------------------------------------- header

def cover(w, h, left, right, big, scale):
    """The name, the promise, and three sentences of a draft with the color each one gets."""
    p = DARK
    out = [svg_open(w, h, p)]
    size = lambda value: int(round(value * scale))
    for index, color in enumerate((GREEN, AMBER, RED)):
        out.append(dot(left + size(12) + index * size(34), 150, size(11), color))
    out.append(text(left, 210, "A SKILL FOR FOUNDERS", p, size=size(21), weight=600, fill=p["muted"], spacing=3))
    out.append(text(left - 4, 210 + size(108), "Traffic-Light", p, size=big, weight=800, family=DISPLAY, spacing=-3))
    out.append(text(left - 4, 210 + size(108) + big + 2, "Pilot Agreements", p, size=big, weight=800, family=DISPLAY, spacing=-3))
    base = 210 + size(108) + big + 2
    out.append(text(left, base + size(68), "What to accept, what to negotiate,", p, size=size(34), weight=500, opacity=0.92))
    out.append(text(left, base + size(112), "and where to walk away.", p, size=size(34), weight=500, opacity=0.92))
    out.append(text(left, base + size(160), "A business view, not a legal one. Every color with its quote.", p, size=size(22), fill=p["muted"]))
    rows = [
        (said("ends on 31 March 2027"), GREEN, "fine to accept", 412),
        (said("liability is unlimited"), AMBER, "to negotiate", 400),
        (said("owned exclusively by Customer"), RED, "stop and think", 520),
    ]
    y = 96
    for quote, color, meaning, width in rows:
        x = right
        out.append(bubble(x, y, size(width), 70, p))
        out.append(text(x + 30, y + 45, quote, p, size=size(27), weight=500))
        out.append(
            '<path d="M{a} {b} v26 h30" fill="none" stroke="{ink}" stroke-opacity="0.55" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" marker-end="url(#arrow)"/>\n'.format(a=x + 96, b=y + 82, ink=p["ink"])
        )
        out.append(dot(x + 152, y + 108, 10, color))
        out.append(text(x + 174, y + 116, meaning, p, size=size(23), weight=600, opacity=0.95))
        y += 164
    out.append("</svg>\n")
    return "".join(out)


def header():
    """The banner at the top of the README, 1600 by 640."""
    return cover(1600, 640, left=96, right=1010, big=100, scale=1.0)


def social_preview():
    """The same cover at 1280 by 640, the size GitHub asks for a social preview."""
    return cover(1280, 640, left=72, right=800, big=80, scale=0.8)


# ---------------------------------------------------------------------- strips

def card_strip(p):
    """The card: a sentence of the draft, a closed question answered with the quote, and the color from a table."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(card(96, 44, 440, 280, p))
    out.append(text(126, 88, "the draft you got", p, size=22, weight=700))
    for index, width in enumerate((350, 300, 370, 260, 330)):
        y = 116 + index * 34
        chosen = index == 2
        out.append(bar(126, y, width, p, opacity=0.6 if chosen else 0.22))
        if chosen:
            out.append(dot(126 + width + 22, y + 5, 7, RED))
    out.append(text(126, 300, said("owned exclusively by Customer"), p, size=19, weight=600))
    out.append(text(316, 362, "read by the model", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(572, 190, 642, 190, p))
    out.append(card(678, 44, 480, 280, p))
    out.append(text(708, 88, "a closed question, a quote", p, size=22, weight=700))
    rows = [("the results belong to the venture?", "the opposite, quoted", "cross"),
            ("an end date or a fixed length?", "yes, quoted", "tick"),
            ("where the data is stored?", "the text does not say", "unknown")]
    for index, (label, fact, mark) in enumerate(rows):
        y = 132 + index * 66
        out.append({"tick": tick, "cross": cross, "unknown": unknown}[mark](724, y, p))
        out.append(text(760, y + 2, label, p, size=21, weight=600))
        out.append(text(760, y + 28, fact, p, size=17, fill=p["muted"]))
    out.append(text(918, 362, "a quote that is not in the text is refused", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1190, 190, 1246, 190, p))
    for index, (color, label) in enumerate(((RED, "stop and think"), (AMBER, "negotiate"), (GREEN, "accept"))):
        y = 92 + index * 84
        out.append(dot(1294, y, 20, color))
        out.append(text(1330, y + 8, label, p, size=24, weight=700))
    out.append(text(1400, 362, "a color from a table", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def list_strip(p):
    """The negotiation list: the same clauses, in the guide's order."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(bubble(96, 96, 440, 150, p))
    out.append(text(130, 156, LQ + "What do I ask for", p, size=30, weight=600))
    out.append(text(130, 204, "before I sign?" + RQ, p, size=30, weight=600))
    out.append(text(316, 322, "what you asked", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(576, 190, 646, 190, p))
    steps = [("a suggested stopping point", RED, "must clauses the text turns around"),
             ("to ask for before signing", AMBER, "must clauses that are missing"),
             ("to try for", AMBER, "wanted clauses, flexible"),
             ("to aim for", None, "jackpot clauses, a bonus")]
    for index, (label, color, note) in enumerate(steps):
        y = 34 + index * 76
        out.append(card(682, y, 560, 60, p, radius=14))
        out.append(light(716, y + 30, 14, color, p))
        out.append(text(744, y + 27, label, p, size=21, weight=700))
        out.append(text(744, y + 49, note, p, size=16, fill=p["muted"]))
    out.append(text(962, 368, "the guide's order, with the guide's reasons", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1274, 190, 1330, 190, p))
    out.append(pill(1352, 152, 190, "your decision", GREEN, p, size=19))
    out.append(text(1447, 226, "what to insist on,", p, size=18, fill=p["muted"], anchor="middle"))
    out.append(text(1447, 250, "what to let go", p, size=18, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def brief_strip(p):
    """The page for the lawyer: the business side, with the quotes, and no contract wording."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    out.append(card(96, 44, 440, 280, p))
    out.append(text(126, 88, "the card", p, size=22, weight=700))
    for index, color in enumerate((RED, AMBER, GREEN, GREEN, None)):
        y = 128 + index * 38
        out.append(light(140, y, 11, color, p))
        out.append(bar(168, y - 5, (300, 250, 320, 270, 290)[index], p, opacity=0.3))
    out.append(text(316, 362, "what the text says, clause by clause", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(572, 190, 642, 190, p))
    out.append(card(678, 30, 520, 310, p))
    out.append(text(708, 74, "business brief for the lawyer", p, size=22, weight=700))
    rows = [("what matters to the venture", 0.9), ("what the text says, quoted", 0.9), ("what is still open", 0.9), ("the founder's questions", 0.9)]
    for index, (label, opacity) in enumerate(rows):
        y = 116 + index * 46
        out.append(dot(722, y - 6, 6, p["ink"], 0.7))
        out.append(text(742, y, label, p, size=21, weight=500, opacity=opacity))
    out.append(pill(708, 286, 330, "no contract wording", AMBER, p, size=18))
    out.append(text(938, 374, "the business side only", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1232, 190, 1288, 190, p))
    out.append(text(1410, 168, "the lawyer", p, size=34, weight=800, anchor="middle", family=DISPLAY))
    out.append(text(1410, 204, "drafts and advises", p, size=20, anchor="middle", opacity=0.9))
    out.append(text(1410, 362, "the authority on wording", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def moved_strip(p):
    """Draft over draft: every clause in the first round and in the second, and the count of what moved."""
    w, h = 1600, 400
    out = [svg_open(w, h, p)]
    first = (RED, AMBER, RED, RED, AMBER, AMBER, AMBER, AMBER, AMBER, AMBER, None, None, None, None)
    second = (GREEN, GREEN, GREEN, AMBER, GREEN, GREEN, AMBER, AMBER, AMBER, GREEN, GREEN, None, None, None)
    for column, (title, colors, x) in enumerate((("draft 1", first, 96), ("draft 2", second, 700))):
        out.append(card(x, 44, 440, 280, p))
        out.append(text(x + 30, 88, title, p, size=22, weight=700))
        for index, color in enumerate(colors):
            cx = x + 52 + (index % 7) * 56
            cy = 150 + (index // 7) * 86
            out.append(light(cx, cy, 18, color, p))
    out.append(text(316, 362, "the customer's first draft", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(572, 190, 664, 190, p))
    out.append(text(920, 362, "after one round of negotiation", p, size=20, fill=p["muted"], anchor="middle"))
    out.append(arrow(1176, 190, 1232, 190, p))
    out.append(text(1400, 150, "8", p, size=96, weight=800, anchor="middle", family=DISPLAY))
    out.append(text(1400, 196, "clauses moved for the better", p, size=20, anchor="middle", opacity=0.9))
    out.append(pill(1310, 226, 180, "0 for the worse", GREEN, p))
    out.append(text(1400, 362, "what moved, counted", p, size=20, fill=p["muted"], anchor="middle"))
    out.append("</svg>\n")
    return "".join(out)


def icon():
    """The plugin icon, 1024 by 1024: a page with a traffic light beside its lines."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024" role="img">\n',
           '<rect width="1024" height="1024" fill="#14213D"/>\n',
           '<rect x="212" y="132" width="600" height="760" rx="72" fill="#F7F4EC"/>\n']
    for index, color in enumerate((GREEN, AMBER, RED)):
        y = 300 + index * 212
        out.append(dot(352, y, 68, color))
        out.append('<rect x="468" y="{y}" width="264" height="48" rx="24" fill="#14213D" fill-opacity="0.86"/>\n'.format(y=y - 24))
    out.append("</svg>\n")
    return "".join(out)


STRIPS = (("the-card", card_strip), ("negotiation-list", list_strip), ("lawyer-brief", brief_strip), ("what-moved", moved_strip))


def drawings():
    files = [("header", header()), ("social-preview", social_preview())]
    for name, maker in STRIPS:
        files.append((name, maker(DARK)))
        files.append((name + "-light", maker(LIGHT)))
    return files


def main():
    os.makedirs(SRC, exist_ok=True)
    renderer = shutil.which("rsvg-convert")
    for name, svg in drawings():
        source = os.path.join(SRC, name + ".svg")
        with open(source, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(svg)
        if renderer:
            subprocess.run([renderer, "--format", "png", "--output", os.path.join(OUT, name + ".png"), source], check=True)
    source = os.path.join(SRC, "icon.svg")
    with open(source, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(icon())
    if renderer:
        subprocess.run([renderer, "--format", "png", "--output", os.path.join(_paths.REPO, ".claude-plugin", "icon.png"), source], check=True)
    print("%d drawings written to assets/src/%s" % (len(drawings()) + 1, "" if renderer else " (rsvg-convert not found: no PNG files rendered)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

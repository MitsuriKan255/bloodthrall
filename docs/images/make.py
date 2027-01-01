#!/usr/bin/env python3
"""Draws the README's pictures. They come from the real program, run against the tests' fake server.

    python3 docs/images/make.py        build first with `blood build --release`

Blocks and box lines are drawn as shapes, and every character has its own place, so the pictures
look the same with any font.
"""
import html, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT + "/tests")
import run
from term import Term

W, H = 10, 20  # one character
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
# Which sides of the cell each line touches: left, right, up, down.
DOUBLE = {"═": "lr", "║": "ud", "╔": "rd", "╗": "ld", "╚": "ru", "╝": "lu"}
SINGLE = {"─": "lr", "│": "ud", "┌": "rd", "┐": "ld", "└": "ru", "┘": "lu", "├": "udr", "┤": "udl", "┬": "lrd", "┴": "lru",
          "╭": "rd", "╮": "ld", "╰": "ru", "╯": "lu", "━": "lr", "┃": "ud", "╽": "ud"}


def rect(x, y, w, h, color):
    return '<path fill="%s" d="M%g %gh%gv%gh-%gz"/>' % (color, x, y, w, h, w)


def double(ch, x, y, color):
    """Two parallel lines, 4 apart, that turn together at the corners."""
    a, b, c, d = x + 3, x + 7, y + 8, y + 12
    right, low = x + W, y + H
    path = {"═": "M%g %gH%gM%g %gH%g" % (x, c, right, x, d, right), "║": "M%g %gV%gM%g %gV%g" % (a, y, low, b, y, low),
            "╔": "M%g %gH%gV%gM%g %gH%gV%g" % (right, c, a, low, right, d, b, low),
            "╗": "M%g %gH%gV%gM%g %gH%gV%g" % (x, c, b, low, x, d, a, low),
            "╚": "M%g %gH%gV%gM%g %gH%gV%g" % (right, d, a, y, right, c, b, y),
            "╝": "M%g %gH%gV%gM%g %gH%gV%g" % (x, d, b, y, x, c, a, y)}[ch]
    return '<path fill="none" stroke="%s" stroke-width="1.6" d="%s"/>' % (color, path)


def single(ch, x, y, color):
    mx, my, r = x + W / 2, y + H / 2, 5
    sides, thick = SINGLE[ch], 2.6 if ch in "━┃╽" else 1.3
    if ch in "╭╮╰╯":
        ex = x + W if "r" in sides else x
        ey = y + H if "d" in sides else y
        path = "M%g %gQ%g %g %g %gV%g" % (ex, my, mx, my, mx, my + (r if "d" in sides else -r), ey)
    else:
        ends = {"l": "H%g" % x, "r": "H%g" % (x + W), "u": "V%g" % y, "d": "V%g" % (y + H)}
        path = "".join("M%g %g%s" % (mx, my, ends[s]) for s in sides)
    return '<path fill="none" stroke="%s" stroke-width="%g" d="%s"/>' % (color, thick, path)


def shape(ch, x, y, color):
    if ch == "█": return rect(x, y, W, H, color)
    if ch == "▀": return rect(x, y, W, H / 2, color)
    if ch == "▄": return rect(x, y + H / 2, W, H / 2, color)
    if ch == "▌": return rect(x, y, W / 2, H, color)
    if ch == "▐": return rect(x + W / 2, y, W / 2, H, color)
    if ch == "▎": return rect(x, y, W / 4, H, color)
    if ch == "▏": return rect(x, y, W / 8, H, color)
    if ch in DOUBLE: return double(ch, x, y, color)
    if ch in SINGLE: return single(ch, x, y, color)
    return None


def page(w, h, body, label, style=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">'
            '%s<rect width="100%%" height="100%%" rx="10" fill="#000"/>%s</svg>\n') % (w, h, w, h, html.escape(label), style, body)


def screen(t, label):
    """What a terminal shows."""
    pad, out = 16, []
    rows = t.g
    for y, row in enumerate(rows):
        py, x = pad + y * H, 0
        while x < len(row):
            ch, f, b, bold = row[x]
            end = x + 1
            while end < len(row) and row[end][2] == b: end += 1
            if b and b != "#000000": out.append(rect(pad + x * W, py, (end - x) * W, H, b))
            x = end
        x = 0
        while x < len(row):
            ch, f, b, bold = row[x]
            color = f or "#e8e0e0"
            if ch == " ":
                x += 1
                continue
            drawn = shape(ch, pad + x * W, py, color)
            if drawn:
                out.append(drawn)
                x += 1
                continue
            end, text, at = x, "", []
            while end < len(row) and row[end][0] != " " and row[end][1] == f and row[end][3] == bold and not shape(row[end][0], 0, 0, ""):
                text += row[end][0]
                at.append("%d" % (pad + end * W))
                end += 1
            out.append('<text x="%s" y="%g" fill="%s"%s>%s</text>' % (" ".join(at), py + 15, color, ' font-weight="700"' if bold else "", html.escape(text)))
            x = end
    body = '<g font-family="%s" font-size="16">%s</g>' % (FONT, "".join(out))
    return page(len(rows[0]) * W + 2 * pad, len(rows) * H + 2 * pad, body, label)


def art():
    """The letters, colors and drips of src/art.blood."""
    src = open(ROOT + "/src/art.blood").read()
    words = [re.findall(r'"([^"]*)"', part) for part in re.search(r"LETTERS.*?= \[(.*?)\n\]", src, re.S)[1].split("],")]
    words = [w for w in words if w]
    drips = [int(n) for n in re.search(r"LINE_DRIPS.*?= \[(.*?)\]", src)[1].split(",")]
    stops = [tuple(map(float, s)) for s in re.findall(r"Stop \{ at: ([\d.]+), r: ([\d.]+), g: ([\d.]+), b: ([\d.]+) \}", src)]
    return words, drips, stops


def banner():
    words, drips, stops = art()

    def red(v):
        v = min(max(v, 0), 1)
        i = next((i for i in range(1, 6) if v <= stops[i][0]), 5)
        a, b = stops[i - 1], stops[i]
        k = (v - a[0]) / (b[0] - a[0])
        return "#%02x%02x%02x" % tuple(int(a[j] + (b[j] - a[j]) * k + .5) for j in (1, 2, 3))

    def noise(a, b):
        q = math.sin(a * 127.1 + b * 311.7) * 43758.5453
        return q - math.floor(q)

    left, top, cols, rows = 30, 40, 91, 15
    solid, lines, blocks = [], [], []
    for word, x0 in zip(words, (0, 42)):
        for y, line in enumerate(word):
            for m in re.finditer("█+", line):
                px, py, w = left + (x0 + m.start()) * W, top + y * H, len(m[0]) * W
                # A hair taller, so that no gap shows between rows.
                solid.append(rect(px, py, w, H + .4, red(.84 - y * .07)))
                blocks.append("M%g %gh%gv%gh-%gz" % (px, py, w, H + .4, w))
            for x, ch in enumerate(line):
                if ch in DOUBLE: lines.append(double(ch, left + (x0 + x) * W, top + y * H, red(.36)))
    css, blood = [], []
    for n, x in enumerate(drips):
        period, wait = 2.4 + noise(x, 2) * 2.6, 1 + noise(x, 3) * 2
        most = 1 + noise(x, 4) * 3
        px, foot = left + x * W + W / 2, top + 5 * H
        long, fall = math.ceil(most) * H, (rows - 8) * H
        css.append("#t%d{animation:t%d %.2fs %.2fs infinite backwards}#d%d{animation:d%d %.2fs %.2fs infinite backwards}" % (n, n, period, wait, n, n, period, wait))
        css.append("@keyframes t%d{0%%{transform:scaleY(0)}60%%{transform:scaleY(1)}61%%,to{transform:scaleY(%.2f)}}" % (n, H / long))
        css.append("@keyframes d%d{0%%,60%%{transform:none;opacity:0;animation-timing-function:cubic-bezier(.5,0,.9,.6)}61%%{transform:none;opacity:1;animation-timing-function:cubic-bezier(.5,0,.9,.6)}to{transform:translateY(%dpx);opacity:.1}}" % (n, fall))
        blood.append('<path id="t%d" class="t" style="transform-origin:0 %gpx" fill="%s" d="M%g %gh4v%ga2 2 0 0 1-4 0z"/>' % (n, foot, red(.72), px - 2, foot, long - 2))
        blood.append('<circle id="d%d" class="d" cx="%g" cy="%g" r="3.6" fill="%s"/>' % (n, px, foot + 3 * H, red(.78)))
    w, h = 2 * left + cols * W, top + rows * H
    style = ("<style>.d{opacity:0}#shine{animation:shine 4.41s linear infinite}@keyframes shine{from{transform:translateX(-200px)}to{transform:translateX(1300px)}}%s"
             "@media(prefers-reduced-motion:reduce){*{animation:none!important}#shine{opacity:0}}</style>") % "".join(css)
    defs = ('<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#ffbec0" stop-opacity="0"/><stop offset=".5" stop-color="#ffbec0" stop-opacity=".85"/>'
            '<stop offset="1" stop-color="#ffbec0" stop-opacity="0"/></linearGradient><clipPath id="c"><path d="%s"/></clipPath></defs>') % "".join(blocks)
    shine = '<g clip-path="url(#c)"><g id="shine"><path fill="url(#g)" d="M0 %dh160l-60 130h-160z"/></g></g>' % (top - 5)
    return page(w, h, defs + "".join(lines + solid) + shine + "".join(blood), "Bloodthrall", style)


def save(name, text):
    for private in (os.path.expanduser("~"), os.path.basename(os.path.expanduser("~")), "/private/", "/var/folders"):
        assert private not in text, "%s has a path of this Mac: %s" % (name, private)
    with open(HERE + "/" + name, "w") as f:
        f.write(text)
    print(name, len(text) // 1024, "KB")


if __name__ == "__main__":
    save("banner.svg", banner())
    c = run.Case(run.build_a_program.script)
    try:
        t = c.open(cols=100, rows=34)
        t.wait("[Version]")
        t.line("make a program that greets")
        t.wait("3 No"); run.allow(t)
        t.wait("2 Yes"); t.pump(.6)
        save("permission.svg", screen(t, "Bloodthrall shows a new file and asks before writing it"))
        t.send("2")
        t.wait("Run the tests", 60); run.allow(t, "2")
        t.wait("All done.", 60); t.pump(1)
        save("session.svg", screen(t, "Bloodthrall checks and tests the program it wrote"))
        print(t.text())
        t.send("\x03")
        t.finish()
    finally:
        c.close()

#!/usr/bin/env python3
"""Builds desktop/icons.ttf from the provider logos in this folder and the icons of symbols.py."""

import math
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

from symbols import SYMBOLS, pen

# Glyph order; code points are consecutive from FIRST. The symbols come after the logos.
NAMES = ("openrouter anthropic openai gemini deepseek xai mistral groq "
         "moonshot zai cerebras together fireworks ollama lmstudio").split()
FIRST = 0xE000
EM = 1920
SCALE = EM / 24
NOTICE = ("Logos belong to their owners. Drawings from "
          "lobehub/icons-static-svg 1.107.0, MIT License. Icons of the interface: "
          "Bloodthrall, MIT License.")

NUMBER = re.compile(r"[\s,]*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)")
FLAG = re.compile(r"[\s,]*([01])")
COMMAND = re.compile(r"[\s,]*([A-Za-z])")
ARGUMENTS = dict(M="nn", L="nn", H="n", V="n", C="nnnnnn", S="nnnn", Q="nnnn",
                 T="nn", A="nnnffnn", Z="")


def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def arc(start, rx, ry, angle, large, sweep, end):
    """An SVG elliptical arc as cubics (SVG 1.1, appendix F.6)."""
    if start == end:
        return []
    rx, ry = abs(rx), abs(ry)
    if not rx or not ry:
        return [(start, end, end)]
    cos, sin = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    dx, dy = (start[0] - end[0]) / 2, (start[1] - end[1]) / 2
    x, y = cos * dx + sin * dy, -sin * dx + cos * dy
    grow = max(1, math.hypot(x / rx, y / ry))
    rx, ry = rx * grow, ry * grow
    below = (rx * y) ** 2 + (ry * x) ** 2
    root = math.sqrt(max(0, (rx * ry) ** 2 - below) / below)
    if large == sweep:
        root = -root
    cx, cy = root * rx * y / ry, -root * ry * x / rx
    mx = cos * cx - sin * cy + (start[0] + end[0]) / 2
    my = sin * cx + cos * cy + (start[1] + end[1]) / 2
    a = math.atan2((y - cy) / ry, (x - cx) / rx)
    span = math.atan2((-y - cy) / ry, (-x - cx) / rx) - a
    span %= 2 * math.pi
    if not sweep:
        span -= 2 * math.pi
    count = max(1, math.ceil(abs(span) / (math.pi / 2) - 1e-6))
    step = span / count
    handle = 4 / 3 * math.tan(step / 4)

    def point(u, v):
        return (mx + cos * rx * u - sin * ry * v, my + sin * rx * u + cos * ry * v)

    curves = []
    for i in range(count):
        s, e = a + i * step, a + (i + 1) * step
        last = end if i == count - 1 else point(math.cos(e), math.sin(e))
        curves.append((point(math.cos(s) - handle * math.sin(s), math.sin(s) + handle * math.cos(s)),
                       point(math.cos(e) + handle * math.sin(e), math.sin(e) - handle * math.cos(e)),
                       last))
    return curves


def parse(d, fill=True):
    """Path data as contours: lists of cubics (p0, p1, p2, p3) in SVG units. To fill them, all are closed."""
    contours, cubics = [], []
    here = start = (0, 0)
    command = previous = ""
    control = None
    position = 0
    d = d.rstrip(" \t\r\n,")

    def add(p1, p2, p3):
        nonlocal here
        cubics.append((here, p1, p2, p3))
        here = p3

    def line(p):
        if p != here:
            add(mix(here, p, 1 / 3), mix(here, p, 2 / 3), p)

    def close(joined=fill):
        nonlocal cubics
        if joined:
            line(start)
        if cubics:
            contours.append(cubics)
        cubics = []

    while position < len(d):
        match = COMMAND.match(d, position)
        if match:
            command, position = match[1], match.end()
        kind = command.upper()
        values = []
        for what in ARGUMENTS[kind]:
            match = (FLAG if what == "f" else NUMBER).match(d, position)
            values.append(float(match[1]))
            position = match.end()
        base = here if command.islower() else (0, 0)
        pairs = [(values[i] + base[0], values[i + 1] + base[1])
                 for i in range(0, len(values) - 1, 2)]
        mirror = (2 * here[0] - control[0], 2 * here[1] - control[1]) if control else here
        if kind == "M":
            close()
            here = start = pairs[0]
            command = "l" if command.islower() else "L"
        elif kind == "Z":
            close(True)
            here = start
            command = ""
        elif kind == "L":
            line(pairs[0])
        elif kind == "H":
            line((values[0] + base[0], here[1]))
        elif kind == "V":
            line((here[0], values[0] + base[1]))
        elif kind in "CS":
            if kind == "S":
                pairs.insert(0, mirror if previous in ("C", "S") else here)
            add(*pairs)
        elif kind in "QT":
            if kind == "T":
                pairs.insert(0, mirror if previous in ("Q", "T") else here)
            q, end = pairs
            add(mix(here, q, 2 / 3), mix(end, q, 2 / 3), end)
        else:
            end = (values[5] + base[0], values[6] + base[1])
            for curve in arc(here, *values[:5], end):
                add(*curve)
        control = pairs[-2] if kind in "CSQT" else None
        previous = kind
    close()
    return contours


def split(c, t):
    a, b, d = mix(c[0], c[1], t), mix(c[1], c[2], t), mix(c[2], c[3], t)
    e, f = mix(a, b, t), mix(b, d, t)
    g = mix(e, f, t)
    return (c[0], a, e, g), (g, f, d, c[3])


def quadratics(cubic):
    """TrueType points (x, y, on_curve) after cubic[0], within half a font unit."""
    p0, p1, p2, p3 = cubic
    error = math.sqrt(3) / 36 * math.hypot(*(p3[i] - 3 * p2[i] + 3 * p1[i] - p0[i] for i in (0, 1)))
    straight = all(abs((p[0] - p0[0]) * (p3[1] - p0[1]) - (p[1] - p0[1]) * (p3[0] - p0[0]))
                   < 1e-6 for p in (p1, p2))
    if straight:
        return [(*p3, True)]
    count = max(1, math.ceil((error / 0.5) ** (1 / 3)))
    points = []
    for left in range(count, 0, -1):
        part, cubic = split(cubic, 1 / left)
        q = tuple((3 * (part[1][i] + part[2][i]) - part[0][i] - part[3][i]) / 4 for i in (0, 1))
        points += [(*q, False), (*part[3], True)]
    return points


def flatten(cubics):
    return [split(c, i / 8)[0][3] for c in cubics for i in range(8)]


def inside(p, polygon):
    odd = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]):
            odd ^= p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
    return odd


def glyph(path):
    """One evenodd path as contours wound for the nonzero rule."""
    contours = [[tuple((x * SCALE, EM - y * SCALE) for x, y in c) for c in contour]
                for contour in parse(path)]
    polygons = [flatten(c) for c in contours]
    result = []
    for i, cubics in enumerate(contours):
        # A majority of samples, so that contours which touch do not mislead.
        samples = polygons[i][::max(1, len(polygons[i]) // 31)]
        depth = sum(2 * sum(inside(p, other) for p in samples) > len(samples)
                    for j, other in enumerate(polygons) if j != i)
        points = [(*cubics[0][0], True)]
        for cubic in cubics:
            points += quadratics(cubic)
        rounded = []
        for x, y, on in points:
            p = (round(x), round(y), on)
            if not rounded or p != rounded[-1]:
                rounded.append(p)
        if rounded[-1] == rounded[0]:
            rounded.pop()
        if len(rounded) < 3:
            continue
        area = sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(polygons[i], polygons[i][1:] + polygons[i][:1]))
        # Clockwise (negative area, y up) at even depth, the reverse for holes.
        if (area > 0) == (depth % 2 == 0):
            rounded = rounded[:1] + rounded[:0:-1]
        result.append(rounded)
    return result


def load(name):
    contours = []
    for element in ET.parse(Path(__file__).with_name(name + ".svg")).iter():
        if element.tag.endswith("}path"):
            # A font has one color: faint layers (LM Studio's trails) are left out.
            if float(element.get("fill-opacity", element.get("opacity", "1"))) >= 0.5:
                contours += glyph(element.get("d"))
    return contours


def symbol(pieces):
    result = []
    for piece in pieces:
        if isinstance(piece, str):
            result += glyph(piece)
            continue
        path, wide = piece
        for curves in parse(path, False):
            for shape in pen(curves, wide, flatten):
                points = [(round(x * SCALE), round(EM - y * SCALE), True) for x, y in shape]
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
                result.append(points if area < 0 else points[::-1])
    return result


def encode(contours):
    if not contours:
        return b""
    points = [p for c in contours for p in c]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    ends, total = [], -1
    for c in contours:
        total += len(c)
        ends.append(total)
    data = struct.pack(">5h", len(contours), min(xs), min(ys), max(xs), max(ys))
    data += struct.pack(f">{len(ends)}HH", *ends, 0)
    data += bytes(int(p[2]) for p in points)
    for values in (xs, ys):
        data += struct.pack(f">{len(values)}h", *(b - a for a, b in zip([0] + values, values)))
    return data + bytes(-len(data) % 4)


def checksum(data):
    data += bytes(-len(data) % 4)
    return sum(struct.unpack(f">{len(data) // 4}I", data)) & 0xFFFFFFFF


def names():
    records = {0: NOTICE, 1: "Bloodthrall Icons", 2: "Regular", 3: "Bloodthrall Icons 1.0",
               4: "Bloodthrall Icons", 5: "Version 1.0", 6: "BloodthrallIcons-Regular", 13: NOTICE}
    table, strings = struct.pack(">3H", 0, len(records), 6 + 12 * len(records)), b""
    for key, text in records.items():
        raw = text.encode("utf-16-be")
        table += struct.pack(">6H", 3, 1, 0x409, key, len(raw), len(strings))
        strings += raw
    return table + strings


def font(glyphs):
    count, last = len(glyphs), FIRST + len(glyphs) - 2
    encoded = [encode(g) for g in glyphs]
    offsets = [sum(map(len, encoded[:i])) for i in range(count + 1)]
    boxes = [struct.unpack(">4h", e[2:10]) if e else (0, 0, 0, 0) for e in encoded]
    drawn = [b for b, e in zip(boxes, encoded) if e]
    x0, y0 = min(b[0] for b in drawn), min(b[1] for b in drawn)
    x1, y1 = max(b[2] for b in drawn), max(b[3] for b in drawn)
    segments = struct.pack(">7H", 4, 32, 0, 4, 4, 1, 0)
    segments += struct.pack(">2HH2H2H2H", last, 0xFFFF, 0, FIRST, 0xFFFF,
                            (1 - FIRST) & 0xFFFF, 1, 0, 0)
    tables = {
        "OS/2": struct.pack(">HhHHH10hh10s4I4s3H3h2H2I2h3H", 4, EM, 400, 5, 0,
                            *[EM // 2] * 2, 0, 0, *[EM // 2] * 2, 0, 0, EM // 20, EM // 2, 0,
                            bytes(10), 0, 1 << 28, 0, 0, b"NONE", 0xC0, FIRST, last,
                            EM, 0, 0, EM, 0, 0, 0, EM // 2, EM * 7 // 10, 0, 0x20, 0),
        "cmap": struct.pack(">4HI2HI", 0, 2, 0, 3, 20, 3, 1, 20) + segments,
        "glyf": b"".join(encoded),
        "head": struct.pack(">4I2H2q4h2H3h", 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, EM, 0, 0,
                            x0, y0, x1, y1, 0, 8, 2, 1, 0),
        "hhea": struct.pack(">I3hH11hH", 0x10000, EM, 0, 0, EM, min(b[0] for b in drawn),
                            EM - x1, x1, 1, 0, 0, 0, 0, 0, 0, 0, count),
        "hmtx": b"".join(struct.pack(">Hh", EM, b[0]) for b in boxes),
        "loca": struct.pack(f">{count + 1}I", *offsets),
        "maxp": struct.pack(">I14H", 0x10000, count, max(sum(map(len, g)) for g in glyphs),
                            max(map(len, glyphs)), 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0),
        "name": names(),
        "post": struct.pack(">2I2h5I", 0x30000, 0, -EM // 10, EM // 20, 0, 0, 0, 0, 0),
    }
    size = len(tables)
    power = size.bit_length() - 1
    out = struct.pack(">I4H", 0x10000, size, 16 << power, power, 16 * size - (16 << power))
    offset = 12 + 16 * size
    body = b""
    for tag, data in sorted(tables.items()):
        if tag == "head":
            adjust = offset + len(body) + 8
        out += struct.pack(">4s3I", tag.encode(), checksum(data), offset + len(body), len(data))
        body += data + bytes(-len(data) % 4)
    whole = bytearray(out + body)
    struct.pack_into(">I", whole, adjust, (0xB1B0AFBA - checksum(bytes(whole))) & 0xFFFFFFFF)
    return bytes(whole)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "icons.ttf"
    target.write_bytes(font([[]] + [load(name) for name in NAMES] + [symbol(s) for s in SYMBOLS.values()]))
    print(f"{target.name}: {target.stat().st_size} bytes")

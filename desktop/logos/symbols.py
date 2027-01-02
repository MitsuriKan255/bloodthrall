"""The icons of the interface where there are no SF Symbols, drawn for Bloodthrall on a grid of 24.

Each one has the name of the SF Symbol in whose place it goes. A drawing is a list of pieces: a path
to fill (a string), or a path to draw with a round pen and how thick the pen is.
"""

import math

PEN = 1.9


def ring(x, y, r):
    return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


def gear():
    """Eight teeth around a hole."""
    out = []
    for i in range(8):
        for turn, r in ((-15, 7.1), (-9.5, 9.3), (9.5, 9.3), (15, 7.1)):
            a = math.radians(i * 45 + turn)
            out.append(f"{12 + r * math.sin(a):.3f} {12 - r * math.cos(a):.3f}")
    return "M" + "L".join(out) + "z"


def seal():
    """A coin with a wavy edge."""
    out = []
    for i in range(8):
        a, b = math.radians(i * 45 - 22.5), math.radians(i * 45 + 22.5)
        start = (12 + 8.3 * math.sin(a), 12 - 8.3 * math.cos(a))
        end = (12 + 8.3 * math.sin(b), 12 - 8.3 * math.cos(b))
        out.append(("M%.3f %.3f" % start if i == 0 else "") + "A3.9 3.9 0 0 1 %.3f %.3f" % end)
    return "".join(out) + "z"


DISC = ring(12, 12, 9.6)
SHEET = "M6.5 3.5h7.5l4.5 4.5v11.5a1 1 0 0 1 -1 1h-11a1 1 0 0 1 -1 -1v-15a1 1 0 0 1 1 -1z"

SYMBOLS = {
    "checkmark": [("M4.5 12.8L9.8 18.2L19.5 6.2", 2.8)],
    "xmark": [("M5.5 5.5L18.5 18.5M18.5 5.5L5.5 18.5", 2.8)],
    "chevron.down": [("M4.5 8.5L12 16L19.5 8.5", 2.8)],
    "chevron.left": [("M15.5 4.5L8 12L15.5 19.5", 2.4)],
    "arrow.up": [("M12 20V4.5M5.5 11L12 4.5L18.5 11", 2.5)],
    "circle.fill": [DISC],
    "stop.fill": ["M6 3.5h12a2.5 2.5 0 0 1 2.5 2.5v12a2.5 2.5 0 0 1 -2.5 2.5h-12a2.5 2.5 0 0 1 -2.5 -2.5v-12a2.5 2.5 0 0 1 2.5 -2.5z"],
    "play.fill": ["M7 4.2v15.6a1 1 0 0 0 1.5 0.87l13 -7.8a1 1 0 0 0 0 -1.74l-13 -7.8a1 1 0 0 0 -1.5 0.87z"],
    "checkmark.circle.fill": [DISC + "M6.4 12.6L7.9 11.1L10.6 13.8L16 7.3L17.6 8.7L10.7 16.9z"],
    "xmark.circle.fill": [DISC + "M8.9 7.4L12 10.5L15.1 7.4L16.6 8.9L13.5 12L16.6 15.1L15.1 16.6L12 13.5L8.9 16.6L7.4 15.1L10.5 12L7.4 8.9z"],
    "checkmark.seal": [(seal(), PEN), ("M8.3 12.3L11 15L15.8 9.3", PEN)],
    "magnifyingglass": [(ring(10.3, 10.3, 6.6), 2), ("M15.2 15.2L20.5 20.5", 2.2)],
    "square.and.pencil": [("M11.5 4.5H6a2 2 0 0 0 -2 2V18a2 2 0 0 0 2 2h11.5a2 2 0 0 0 2 -2v-5.5", PEN),
                          ("M10 11.6L18.2 3.4a1.5 1.5 0 0 1 2.1 0l0.3 0.3a1.5 1.5 0 0 1 0 2.1L12.4 14L9.2 14.8z", 1.7)],
    "gearshape": [(gear(), PEN), (ring(12, 12, 2.9), PEN)],
    "folder": [("M3.5 18V6a1.5 1.5 0 0 1 1.5 -1.5h4.2l2.3 2.7h7.5a1.5 1.5 0 0 1 1.5 1.5V18a1.5 1.5 0 0 1 -1.5 1.5h-14a1.5 1.5 0 0 1 -1.5 -1.5z", PEN)],
    "exclamationmark.triangle": [("M12 3.8L21.3 19.8H2.7z", 2), ("M12 9.8V14", 2), ring(12, 16.9, 1.15)],
    "info.circle": [(ring(12, 12, 8.8), PEN), ("M12 11.4V16.2", 2), ring(12, 8, 1.2)],
    "network": [(ring(12, 12, 8.8), 1.8), ("M12 3.2C8 7.5 8 16.5 12 20.8M12 3.2C16 7.5 16 16.5 12 20.8M3.2 12H20.8", 1.6)],
    "slider.horizontal.3": [("M3.5 6H20.5M3.5 12H20.5M3.5 18H20.5", 1.7), ring(8.5, 6, 2.3), ring(15.5, 12, 2.3), ring(8.5, 18, 2.3)],
    "textformat.size": [("M2.5 18.5L6.2 9.5L9.9 18.5M3.8 15.5H8.6", 1.8), ("M11.5 18.5L16.5 5.5L21.5 18.5M13.2 14.3H19.8", 2)],
    "bell": [("M5 17c1.3 -1.6 1.6 -3.3 1.6 -6.6a5.4 5.4 0 0 1 10.8 0c0 3.3 0.3 5 1.6 6.6z", PEN), ("M10 20.3a2.2 2.2 0 0 0 4 0", 1.8)],
    "key": [(ring(7.7, 12, 4.2), 2), ("M11.9 12H21.2V15.2M17.4 12V14.8", 2)],
    "cpu": [("M7.5 6h9a1.5 1.5 0 0 1 1.5 1.5v9a1.5 1.5 0 0 1 -1.5 1.5h-9a1.5 1.5 0 0 1 -1.5 -1.5v-9a1.5 1.5 0 0 1 1.5 -1.5z", PEN),
            "M9.8 9.8h4.4v4.4h-4.4z", ("M9 2.8V6M15 2.8V6M9 18V21.2M15 18V21.2M2.8 9H6M2.8 15H6M18 9H21.2M18 15H21.2", 1.6)],
    "lock": [("M6.5 10.8h11a1.5 1.5 0 0 1 1.5 1.5v6.7a1.5 1.5 0 0 1 -1.5 1.5h-11a1.5 1.5 0 0 1 -1.5 -1.5v-6.7a1.5 1.5 0 0 1 1.5 -1.5z", PEN), ("M8 10.8V7.6a4 4 0 0 1 8 0V10.8", PEN)],
    "doc.text": [(SHEET, PEN), ("M9 11.2H15M9 14.2H15M9 17.2H12.5", 1.6)],
    "book": [("M12 6.3C9.8 4.7 6.8 4.3 3.3 4.6V17.9C6.8 17.6 9.8 18 12 19.6C14.2 18 17.2 17.6 20.7 17.9V4.6C17.2 4.3 14.2 4.7 12 6.3V19.6", PEN)],
    "keyboard": [("M4 6h16a1.5 1.5 0 0 1 1.5 1.5v9a1.5 1.5 0 0 1 -1.5 1.5h-16a1.5 1.5 0 0 1 -1.5 -1.5v-9a1.5 1.5 0 0 1 1.5 -1.5z", PEN),
                 ring(6.6, 9.7, 0.95), ring(10.2, 9.7, 0.95), ring(13.8, 9.7, 0.95), ring(17.4, 9.7, 0.95), ("M8 14.3H16", 1.8)],
    "arrow.uturn.backward": [("M8.5 4L3.8 8.7L8.5 13.4M3.8 8.7H14.7a5.4 5.4 0 0 1 0 10.8H9.5", 2)],
    "arrow.down.circle": [(ring(12, 12, 8.8), PEN), ("M12 7.2V16.4M8.2 12.8L12 16.6L15.8 12.8", 1.9)],
}


def pen(curves, wide, flatten):
    """What a round pen leaves along one line: a box for each stretch and a disc where it turns.
    They overlap, and all are wound the same way, so together they are one shape."""
    points = [curves[0][0]]
    for c in curves:
        straight = all(abs((p[0] - c[0][0]) * (c[3][1] - c[0][1]) - (p[1] - c[0][1]) * (c[3][0] - c[0][0])) < 1e-6 for p in c[1:3])
        points += [c[3]] if straight else flatten([c])
    points = [p for i, p in enumerate(points) if i == 0 or math.dist(p, points[i - 1]) > 1e-6]
    half, out, turns = wide / 2, [], [0, len(points) - 1]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        d = math.dist(a, b)
        x, y = (b[0] - a[0]) / d * half, (b[1] - a[1]) / d * half
        out.append([(a[0] - y, a[1] + x), (b[0] - y, b[1] + x), (b[0] + y, b[1] - x), (a[0] + y, a[1] - x)])
        if i:
            o = points[i - 1]
            e = math.dist(o, a)
            if ((a[0] - o[0]) * (b[0] - a[0]) + (a[1] - o[1]) * (b[1] - a[1])) / d / e < 0.97:
                turns.append(i)
    for i in turns:
        x, y = points[i]
        out.append([(x + half * math.cos(k * math.pi / 8), y - half * math.sin(k * math.pi / 8)) for k in range(16)])
    return out

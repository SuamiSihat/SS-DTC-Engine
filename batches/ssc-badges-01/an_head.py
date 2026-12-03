"""Anime-style heads, head-local coords (head centre 0,0, chin ~y104)."""
import itertools

_n = itertools.count(1)

LINE = "#3A2530"
SKIN = "#FDE3CF"
SKIN_S = "#F3BFA6"
SKIN_L = "#D9967E"
BLUSH = "#FF8F9A"
MOUTH = "#8A2E3B"
TONGUE = "#F27F8A"


def uid(p):
    return f"{p}{next(_n)}"


def ln(d, c=LINE, w=3.5):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def fill(d, c, stroke=LINE, w=3.5):
    return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def shade(d, c, op=1):
    return f'<path d="{d}" fill="{c}" opacity="{op}"/>'


def locks(pts, bend=0):
    """Polyline of alternating tips/valleys joined by gently curved strokes."""
    d = ""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d += f" Q{(x0 + x1) / 2 + bend:.0f} {(y0 + y1) / 2:.0f} {x1} {y1}"
    return d


def eye(x, y, side, dark, light, s=1.0, female=False, kind="open"):
    xi, xo = x - side * 20 * s, x + side * 21 * s
    if kind == "shut":  # happy closed eye
        out = ln(f"M{x - 19 * s:.0f} {y + 8 * s:.0f} Q{x} {y - 12 * s:.0f} {x + 19 * s:.0f} {y + 8 * s:.0f}", LINE, 5 * s)
        if female:
            out += ln(f"M{xo:.0f} {y + 4 * s:.0f} L{xo + side * 8 * s:.0f} {y - 2 * s:.0f}", LINE, 3 * s)
        return out
    g = uid("iris")
    rx, ry = (14 * s, 19 * s) if female else (12 * s, 16 * s)
    out = (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{dark}"/>'
           f'<stop offset="1" stop-color="{light}"/></linearGradient></defs>')
    out += fill(f"M{xi:.0f} {y:.0f} Q{x} {y - 18 * s:.0f} {xo:.0f} {y - 4 * s:.0f} Q{xo - side * 2 * s:.0f} {y + 16 * s:.0f} {x} {y + 19 * s:.0f} "
                f"Q{xi:.0f} {y + 16 * s:.0f} {xi:.0f} {y:.0f} Z", "#FFFFFF", LINE, 1.5)
    out += f'<ellipse cx="{x}" cy="{y + 3 * s:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#{g})" stroke="{LINE}" stroke-width="1.5"/>'
    out += f'<ellipse cx="{x}" cy="{y + 4 * s:.0f}" rx="{rx * 0.45:.0f}" ry="{ry * 0.5:.0f}" fill="#1A1020"/>'
    out += shade(f"M{x - rx:.0f} {y - 4 * s:.0f} Q{x} {y - ry:.0f} {x + rx:.0f} {y - 4 * s:.0f} L{x + rx:.0f} {y + 2 * s:.0f} Q{x} {y - 6 * s:.0f} {x - rx:.0f} {y + 2 * s:.0f} Z", "#1A1020", 0.45)
    out += f'<circle cx="{x + side * -rx * 0.35:.0f}" cy="{y - ry * 0.3:.0f}" r="{rx * 0.42:.1f}" fill="#fff"/>'
    out += f'<circle cx="{x + side * rx * 0.4:.0f}" cy="{y + ry * 0.5:.0f}" r="{rx * 0.2:.1f}" fill="#fff" opacity=".9"/>'
    out += ln(f"M{xi:.0f} {y - 1:.0f} Q{x} {y - 22 * s:.0f} {xo:.0f} {y:.0f}", LINE, (6.5 if female else 5.5) * s)
    out += ln(f"M{xo - side * 3:.0f} {y - 1:.0f} L{xo + side * 8 * s:.0f} {y - 7 * s:.0f}", LINE, 4 * s)
    if female:
        out += ln(f"M{xo - side * 7:.0f} {y - 7 * s:.0f} L{xo + side * 3 * s:.0f} {y - 15 * s:.0f}", LINE, 3 * s)
    out += ln(f"M{x + side * 4 * s:.0f} {y + 20 * s:.0f} Q{x + side * 15 * s:.0f} {y + 18 * s:.0f} {xo - side * 2:.0f} {y + 8 * s:.0f}", LINE, 2)
    return out


def eyes(kind, dx, y, dark, light, s, female):
    out = ""
    for side in (-1, 1):
        k = kind
        if kind == "wink":
            k = "open" if side < 0 else "shut"
        out += eye(side * dx, y, side, dark, light, s, female, "shut" if k == "laugh" else k)
    return out


def blush(dx, y, rx=17):
    g = uid("blush")
    out = (f'<defs><radialGradient id="{g}"><stop offset="0" stop-color="{BLUSH}" stop-opacity=".7"/>'
           f'<stop offset="1" stop-color="{BLUSH}" stop-opacity="0"/></radialGradient></defs>')
    for side in (-1, 1):
        cx = side * dx
        out += f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="{rx * 0.55:.0f}" fill="url(#{g})"/>'
        out += "".join(ln(f"M{cx - 9 + i * 7} {y + 4} L{cx - 5 + i * 7} {y - 4}", "#E46A78", 1.8) for i in range(3))
    return out


def mouth(w, top, depth):
    return (fill(f"M{-w} {top} Q0 {top + 5} {w} {top} Q{w * 0.75:.0f} {top + depth} 0 {top + depth} Q{-w * 0.75:.0f} {top + depth} {-w} {top} Z", MOUTH, LINE, 3)
            + shade(f"M{-w + 5} {top + 1.5} Q0 {top + 6} {w - 5} {top + 1.5} L{w - 8} {top + 6} Q0 {top + 10} {-w + 8} {top + 6} Z", "#FFFFFF")
            + shade(f"M{-w * 0.55:.0f} {top + depth * 0.72:.0f} Q0 {top + depth * 0.38:.0f} {w * 0.55:.0f} {top + depth * 0.72:.0f} "
                    f"Q{w * 0.3:.0f} {top + depth - 1.5} 0 {top + depth - 1.5} Q{-w * 0.3:.0f} {top + depth - 1.5} {-w * 0.55:.0f} {top + depth * 0.72:.0f} Z", TONGUE))


def _face_with_shadow(face_d, tips, extra_shadow=""):
    c = uid("face")
    shadow = "M-100 -120 L100 -120 L100 " + str(tips[0][1] + 12) + " L" + " L".join(f"{x} {y + 12}" for x, y in tips) + " L-100 -120 Z"
    return (fill(face_d, SKIN)
            + f'<clipPath id="{c}"><path d="{face_d}"/></clipPath>'
            + f'<g clip-path="url(#{c})">{shade(shadow, SKIN_S)}{extra_shadow}</g>')


def man_head(kind="open", hair="#1F2442", hl="#4C5D94", hs="#11152B"):
    face = "M-74 -30 C-76 20 -66 50 -40 80 C-24 96 -10 104 0 106 C10 104 24 96 40 80 C66 50 76 20 74 -30 C70 -90 -70 -90 -74 -30 Z"
    tips = [(82, 24), (72, -30), (64, -6), (56, -38), (46, -14), (38, -42), (30, -4), (20, -46), (12, -20), (2, -46),
            (-8, -2), (-18, -44), (-26, -18), (-36, -42), (-44, -4), (-54, -36), (-64, -10), (-72, -30), (-82, 24)]
    top = ("M-92 36 C-104 -40 -84 -104 -48 -122 L-60 -148 L-22 -134 L-12 -164 L16 -138 L42 -158 L48 -128 L86 -130 "
           "L74 -102 C98 -76 104 -20 94 36 L82 24")
    bangs = top + locks(tips, bend=-3) + " Z"
    ring = "M-58 -96 Q0 -122 58 -100 L52 -88 L42 -98 L32 -86 L20 -100 L8 -88 L-4 -102 L-16 -88 L-28 -100 L-40 -88 L-50 -98 Z"
    return (
        fill("M-72 2 C-92 -8 -96 26 -84 38 C-80 44 -74 46 -70 42 Z", SKIN) + fill("M72 2 C92 -8 96 26 84 38 C80 44 74 46 70 42 Z", SKIN)
        + ln("M-80 12 Q-86 22 -78 32", SKIN_L, 2) + ln("M80 12 Q86 22 78 32", SKIN_L, 2)
        + _face_with_shadow(face, tips)
        + fill(bangs, hair, hs, 3.5)
        + shade(ring, hl)
        + ln("M-40 -60 L-30 -20", hs, 2.5) + ln("M8 -70 L4 -30", hs, 2.5) + ln("M44 -62 L36 -26", hs, 2.5)
        + ln("M-54 -18 Q-36 -32 -16 -28", hs, 5) + ln("M16 -28 Q36 -32 54 -18", hs, 5)
        + eyes(kind, 32, 12, "#1C2C5C", "#5B86C9", 1.0, False)
        + ln("M3 44 L-1 50 L5 51", SKIN_L, 2.5)
        + blush(48, 52)
        + mouth(24, 66, 24)
    )


def woman_hair_back(hair="#7A4528", hs="#4E2916"):
    return (fill("M-96 -10 C-112 -110 -40 -150 8 -148 C90 -146 118 -76 106 10 C102 80 116 150 138 222 "
                 "Q100 244 60 228 L-60 228 Q-100 244 -136 222 C-108 150 -96 80 -96 -10 Z", hair, hs, 3.5)
            + ln("M88 40 Q98 120 118 200", hs, 2.5) + ln("M-86 40 Q-92 120 -112 196", hs, 2.5))


def woman_head(kind="smile", hair="#7A4528", hl="#B87A4E", hs="#4E2916"):
    k = {"smile": "open", "wink": "wink", "laugh": "laugh"}[kind]
    face = "M-70 -10 C-72 40 -50 80 -20 98 C-8 104 8 104 20 98 C50 80 72 40 70 -10 C66 -76 -66 -76 -70 -10 Z"
    tips = [(90, 44), (82, 8), (74, 30), (64, -20), (52, 2), (42, -34), (30, -4), (18, -42), (6, -12), (-6, -44),
            (-18, -8), (-30, -40), (-42, -8), (-54, -32), (-62, -2), (-72, -22), (-80, 30), (-88, 44)]
    bangs = "M-88 44 C-102 -66 -34 -122 12 -120 C80 -118 108 -62 92 44 L90 44" + locks(tips, bend=-5) + " Z"
    ring = "M-60 -84 Q0 -112 60 -86 L54 -74 L44 -84 L32 -72 L20 -86 L8 -74 L-4 -88 L-16 -74 L-28 -86 L-40 -74 L-52 -84 Z"
    side = lambda m: fill(f"M{-86 * m} 14 C{-98 * m} 80 {-100 * m} 140 {-92 * m} 198 L{-80 * m} 172 L{-74 * m} 206 "
                          f"C{-68 * m} 150 {-68 * m} 80 {-66 * m} 26 Z", hair, hs, 3)
    return (
        _face_with_shadow(face, tips)
        + fill(bangs, hair, hs, 3.5) + side(1) + side(-1)
        + shade(ring, hl)
        + ln("M-30 -80 Q-36 -50 -30 -30", hs, 2.2) + ln("M30 -84 Q40 -60 40 -34", hs, 2.2)
        + ln("M-50 -16 Q-34 -30 -16 -27", hs, 3.5) + ln("M16 -27 Q34 -30 50 -16", hs, 3.5)
        + eyes(k, 30, 16, "#4A2614", "#C88A55", 1.1, True)
        + ln("M2 46 L0 49", SKIN_L, 2.5)
        + blush(46, 58, 16)
        + mouth(19, 68, 19)
    )

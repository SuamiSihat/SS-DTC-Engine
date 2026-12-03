"""Anime-style torsos and hands (head-local coords unless noted)."""
from an_head import LINE, SKIN, SKIN_S, fill, ln, shade


def _darker(hexc, k=0.78):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{max(0, int(v * k)):02X}" for v in (r, g, b))


def neck(w, top, bottom):
    return (fill(f"M{-w} {top} L{-w - 2} {bottom} L{w + 2} {bottom} L{w} {top} Z", SKIN)
            + shade(f"M{-w} {top + 8} Q0 {top + 40} {w} {top + 8} L{w + 1} {top + 34} Q0 {top + 58} {-w - 1} {top + 34} Z", SKIN_S))


def man_torso(shirt, kind="polo"):
    d = _darker(shirt)
    body = "M-195 600 L-188 225 C-182 172 -142 146 -92 136 L-30 125 Q0 152 30 125 L92 136 C142 146 182 172 188 225 L195 600 Z"
    s = neck(30, 84, 148) + fill(body, shirt)
    s += shade("M-188 232 C-160 280 -150 420 -156 600 L-195 600 Z", d) + shade("M188 232 C160 280 150 420 156 600 L195 600 Z", d)
    s += ln("M-122 270 Q-112 380 -120 520", d, 3) + ln("M122 270 Q112 380 120 520", d, 3)
    if kind == "polo":
        s += shade("M-30 140 L0 172 L30 140 L40 160 L0 196 L-40 160 Z", d)
        s += fill("M-36 116 L0 160 L-22 188 L-64 140 Z", shirt) + fill("M36 116 L0 160 L22 188 L64 140 Z", shirt)
        s += ln("M0 164 L0 270", LINE, 3) + '<circle cx="8" cy="204" r="4.5" fill="#E8EEF8"/><circle cx="8" cy="240" r="4.5" fill="#E8EEF8"/>'
    else:
        s += shade("M-34 128 Q0 168 34 128 L40 142 Q0 186 -40 142 Z", d) + ln("M-34 127 Q0 168 34 127", LINE, 4)
    return s


def woman_torso(body, sleeve=None):
    d = _darker(body, 0.86)
    s = neck(23, 74, 144)
    s += fill("M-152 600 L-148 232 C-145 182 -115 152 -70 142 L-26 130 Q0 160 26 130 L70 142 C115 152 145 182 148 232 L152 600 Z", body)
    s += shade("M-148 240 C-126 290 -118 420 -122 600 L-152 600 Z", d) + shade("M148 240 C126 290 118 420 122 600 L152 600 Z", d)
    if sleeve:
        for m in (1, -1):
            s += fill(f"M{-26 * m} 130 L{-70 * m} 142 C{-115 * m} 152 {-145 * m} 182 {-148 * m} 232 L{-150 * m} 340 L{-104 * m} 340 "
                      f"Q{-80 * m} 220 {-26 * m} 130 Z", sleeve)
    s += shade("M-28 134 Q0 170 28 134 L34 146 Q0 184 -34 146 Z", d) + ln("M-28 132 Q0 168 28 132", LINE, 4)
    return s


def thumbs_up(x, y, s=1.0, sleeve=None, flip=False, arm=200):
    f = -1 if flip else 1
    cuff = fill(f"M-58 {arm - 40} L-54 {arm + 260} L62 {arm + 260} L58 {arm - 40} Q0 {arm - 58} -58 {arm - 40} Z", sleeve) if sleeve else ""
    return (
        f'<g transform="translate({x} {y}) scale({s * f} {s})">'
        + fill(f"M-28 30 L-32 {arm} L32 {arm} L28 30 Z", SKIN) + shade(f"M10 40 L28 40 L32 {arm} L14 {arm} Z", SKIN_S) + cuff
        + fill("M-38 -30 Q-40 -44 -26 -46 L26 -44 Q42 -42 40 -26 L40 30 Q38 46 20 46 L-22 46 Q-40 44 -40 28 Z", SKIN)
        + shade("M-30 30 L40 26 Q38 46 20 46 L-22 46 Q-36 44 -38 36 Z", SKIN_S)
        + ln("M-6 -20 Q18 -26 40 -20", LINE, 2.5) + ln("M-6 0 Q18 -6 40 0", LINE, 2.5) + ln("M-6 20 Q18 14 40 20", LINE, 2.5)
        + fill("M-36 -28 C-44 -70 -38 -100 -20 -104 C-4 -108 6 -94 2 -76 C0 -60 -6 -44 -4 -30 Z", SKIN)
        + ln("M-24 -96 Q-14 -100 -6 -94", SKIN_S, 3) + "</g>"
    )


def fist(x, y, s=1.0, rot=0, sleeve="#1C3A7A", elbow=(0, 190)):
    ex, ey = elbow
    return (
        f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
        + fill(f"M{ex - 52} {ey + 10} L{ex - 40} {ey + 260} L{ex + 70} {ey + 260} L{ex + 52} {ey + 10} Q{ex} {ey - 12} {ex - 52} {ey + 10} Z", sleeve)
        + fill(f"M-28 20 L{ex - 30} {ey + 16} L{ex + 30} {ey + 16} L28 20 Z", SKIN)
        + shade(f"M8 26 L28 20 L{ex + 30} {ey + 16} L{ex + 10} {ey + 16} Z", SKIN_S)
        + fill("M-38 -34 Q-38 -46 -24 -46 L24 -46 Q38 -46 38 -32 L38 22 Q36 36 20 36 L-20 36 Q-38 36 -38 22 Z", SKIN)
        + ln("M-14 -46 V-16", LINE, 2.5) + ln("M2 -46 V-14", LINE, 2.5) + ln("M18 -46 V-16", LINE, 2.5)
        + fill("M-38 0 Q-8 -8 22 2 Q26 18 6 20 Q-26 22 -38 16 Z", SKIN) + shade("M-30 24 L30 24 Q28 34 18 36 L-20 36 Q-32 34 -30 24 Z", SKIN_S)
        + "</g>"
    )


def crossed_arms(w, sleeve):
    a = w - 30

    def fingers(x, y, m):
        return "".join(fill(f"M{x + m * i * 15 - 7} {y + i * 3} h14 v30 a7 7 0 0 1 -14 0 Z", SKIN, LINE, 2.5) for i in range(3))

    return (
        fill(f"M{-a} 270 Q0 246 {a} 286 L{a} 332 Q0 296 {-a} 316 Z", SKIN)
        + shade(f"M{-a} 302 Q0 284 {a} 318 L{a} 332 Q0 296 {-a} 316 Z", SKIN_S)
        + fill(f"M{-w} 214 Q{-w + 30} 206 {-a + 22} 220 L{-a + 26} 344 Q{-w + 20} 356 {-w + 2} 348 Z", sleeve)
        + fill(f"M{w} 214 Q{w - 30} 206 {a - 22} 220 L{a - 26} 344 Q{w - 20} 356 {w - 2} 348 Z", sleeve)
        + fill(f"M{a - 10} 300 Q0 284 {-a + 10} 330 L{-a + 14} 378 Q0 334 {a - 6} 348 Z", SKIN)
        + shade(f"M{a - 8} 334 Q0 320 {-a + 12} 362 L{-a + 14} 378 Q0 334 {a - 6} 348 Z", SKIN_S)
        + fingers(a - 34, 264, 1) + fingers(-a + 28, 298, -1)
    )


def hand_on_shoulder(x, y, s=1.0, rot=0):
    fingers = "".join(fill(f"M{-30 + i * 17} -10 h15 v{38 - abs(i - 1.5) * 6:.0f} a7.5 7.5 0 0 1 -15 0 Z", SKIN, LINE, 2.5) for i in range(4))
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            + fill("M-40 -14 Q-40 -40 0 -40 Q40 -40 40 -14 Q40 4 0 4 Q-40 4 -40 -14 Z", SKIN) + fingers + "</g>")

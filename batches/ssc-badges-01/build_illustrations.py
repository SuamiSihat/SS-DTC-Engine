"""Anime couple illustrations (no text, no logo), transparent background.

python batches/ssc-badges-01/build_illustrations.py [--no-preview]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from an_body import crossed_arms, fist, hand_on_shoulder, man_torso, thumbs_up, woman_torso  # noqa: E402
from an_head import man_head, woman_hair_back, woman_head  # noqa: E402

ROOT = HERE.parents[1]
OUT = HERE / "svg" / "illustration"
QA = HERE / "qa"
W, H = 1200, 900
SHIRT = "#1C3A7A"
PINK = "#EE6E9B"
WHITE = "#FFFFFF"


def g(x, y, s, body, r=0, gid=None):
    i = f' id="{gid}"' if gid else ""
    return f'<g{i} transform="translate({x} {y}) rotate({r}) scale({s})">{body}</g>'


def man(x, y, s, shirt_kind, face, extra="", r=0):
    return g(x, y, s, man_torso(SHIRT, shirt_kind) + man_head(face) + extra, r, "man")


def woman(x, y, s, body, face, sleeve=None, extra="", r=0):
    return g(x, y, s, woman_hair_back() + woman_torso(body, sleeve) + woman_head(face) + extra, r, "woman")


SCENES = {
    "couple-1-thumbs-up": lambda: (
        man(400, 300, 1.2, "polo", "open")
        + woman(800, 330, 1.1, PINK, "wink")
        + f'<g id="hands">{thumbs_up(985, 560, 1.0, sleeve=PINK, flip=True, arm=170)}{thumbs_up(205, 600, 1.2, sleeve=SHIRT, arm=200)}</g>'
    ),
    "couple-2-arms-crossed": lambda: (
        man(400, 300, 1.2, "tee", "open", crossed_arms(175, SHIRT))
        + woman(800, 330, 1.1, WHITE, "smile", extra=crossed_arms(140, WHITE))
    ),
    "couple-3-cheering": lambda: (
        man(380, 320, 1.2, "tee", "laugh")
        + woman(830, 340, 1.1, PINK, "laugh")
        + f'<g id="hands">{fist(590, 520, 1.15, rot=-8, sleeve=SHIRT, elbow=(-70, 160))}{fist(690, 560, 1.05, rot=8, sleeve=PINK, elbow=(70, 160))}</g>'
    ),
    "couple-4-hug": lambda: (
        man(470, 290, 1.25, "polo", "open")
        # man's arm runs behind her shoulders to the hand on her far shoulder
        + f'<g id="man-arm"><path d="M690 470 Q780 470 836 520 L820 566 Q760 520 690 530 Z" fill="{SHIRT}" stroke="#3A2530" stroke-width="3.5" stroke-linejoin="round"/></g>'
        + woman(690, 380, 1.1, WHITE, "wink", sleeve=PINK, r=-8)
        + f'<g id="hands">{hand_on_shoulder(842, 548, 1.15, rot=-20)}</g>'
    ),
}


def svg(name, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            f"<title>SS Clinic couple illustration - {name}</title>\n"
            f'<defs><clipPath id="frame"><rect width="{W}" height="{H}"/></clipPath></defs>\n'
            f'<g clip-path="url(#frame)">\n{body}\n</g>\n</svg>\n')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = []
    for name, fn in SCENES.items():
        f = OUT / f"{name}.svg"
        f.write_text(svg(name, fn()), encoding="utf-8")
        files.append(f)
    print(f"wrote {len(files)} SVGs to {OUT.relative_to(ROOT)} ({sum(f.stat().st_size for f in files) // 1024} KB)")
    if "--no-preview" in sys.argv:
        return
    from playwright.sync_api import sync_playwright
    cells = "".join(f'<div><img src="{f.as_uri()}"><p>{f.stem}</p></div>' for f in files)
    html = QA / "illustration-sheet.html"
    html.write_text("<style>body{margin:0;display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:10px;"
                    "background:#e9edf2;font:16px sans-serif}img{width:100%;background:#fff}p{margin:2px}</style>" + cells,
                    encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        page = b.new_page(viewport={"width": 1600, "height": 1000})
        page.goto(html.as_uri())
        page.screenshot(path=str(QA / "preview-illustration-sheet.png"), full_page=True)
        b.close()
    print(f"preview: {(QA / 'preview-illustration-sheet.png').relative_to(ROOT)}")


if __name__ == "__main__":
    main()

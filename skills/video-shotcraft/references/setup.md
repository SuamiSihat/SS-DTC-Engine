# video-shotcraft setup

## Prerequisites

| Tool | Version | Check |
|---|---|---|
| Node.js | >= 18 | `node --version` |
| npm | >= 9 | `npm --version` |
| ffmpeg | any | `ffmpeg -version` |
| ffprobe | any | `ffprobe -version` |
| Python | >= 3.9 | `python --version` |

Remotion downloads its own headless Chrome on first render. No separate Chrome install needed.

## Install

```bash
# From project root
git clone https://github.com/Vincentwei1021/video-shotcraft.git vendor/video-shotcraft

# Install Remotion template dependencies
cd vendor/video-shotcraft/template
npm install

# Smoke test: render one frame
npx remotion render src/index.ts AiflPromo --frames=0 out/test.png
```

## Linux headless notes

On a headless Linux box (CI or remote server):
- Pass `--concurrency=1` on <= 2 core machines
- Use `chrome-headless-shell` if system Chromium dropped old headless mode
- If `remotion.media` CDN is unreachable, pass `--browser-executable=<path>`

## Optional: Beat sync (librosa)

For music-driven promos with beat-locked cuts:

```bash
pip install librosa scipy
# or with uv:
uv pip install librosa scipy
```

## Optional: JianYing export

```bash
cd vendor/video-shotcraft/jianying-export
python -m venv .venv && source .venv/bin/activate
pip install pyJianYingDraft
python smoke_test.py  # verify
```

## Directory structure after setup

```
SS-DTC-Engine/
├── vendor/
│   └── video-shotcraft/          # upstream repo (git-ignored)
│       ├── SKILL.md
│       ├── references/
│       ├── demos/
│       ├── template/             # npm install here
│       ├── assets/
│       │   ├── lib/              # reusable Remotion components
│       │   └── scripts/          # capture, sfx-source
│       ├── gallery/
│       ├── workbench/
│       └── jianying-export/
├── scripts/
│   ├── shotcraft_render.py       # Python bridge to Remotion
│   ├── sfx_source.py             # Freesound SFX (adapted from upstream)
│   └── beat_sync.py              # Beat analysis (librosa wrapper)
└── skills/
    └── video-shotcraft/
        └── SKILL.md              # this skill
```

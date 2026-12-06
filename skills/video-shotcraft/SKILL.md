---
name: video-shotcraft
description: Create cinematic product promo videos for DTC brands using Remotion, real page captures, 124 shot recipe cards and beat-synced sound design. Use for product launch promos, brand showcase films, feature demos or any video that is NOT a talking-head Reel (those go through dtc-reels-editor). Requires Node.js + Remotion.
---

# video-shotcraft (DTC Engine integration)

Cinematic product promo videos from screenshots, brand assets and copy — built with Remotion (React components, deterministic frame rendering). This wraps the upstream [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) skill, adapted for DTC brand contexts.

**When to use this vs other skills:**
| Need | Skill |
|---|---|
| Doctor talking-head Reels | `dtc-reels-editor` |
| Masterclass series | `masterclass-editor` |
| Static image ads | `static-ad-designer` |
| Product promo / launch film (no talking head) | **video-shotcraft** |
| Single animated overlay for a Reel | `motion-graphics` (Pillow) or shotcraft single-shot mode |

Tools: `scripts/shotcraft_render.py` (Python bridge to Remotion), `scripts/sfx_source.py` (Freesound SFX), `scripts/beat_sync.py` (beat analysis). Upstream repo cloned to `vendor/video-shotcraft/`.

## 1. Setup (one-time)

```bash
# Clone upstream into vendor/
git clone https://github.com/Vincentwei1021/video-shotcraft.git vendor/video-shotcraft

# Install Remotion in the template workspace
cd vendor/video-shotcraft/template
npm install

# Verify
npx remotion render src/index.ts AiflPromo --frames=0 out/test.png
```

Requirements: Node.js >= 18, npm, ffmpeg/ffprobe (already in the DTC Engine).

## 2. Brand integration

Before starting a promo, load brand context the same way as any DTC batch:

1. Read `brands/<slug>/brand.json` for colours, fonts, logo paths.
2. Run `scripts/check_brand.py` on all text before rendering.
3. Product images: use real pack shots from `brands/<slug>/assets/`, never AI-generated.
4. Prices from `brands/<slug>/prices.json`, never typed by hand.

The video's visual language must grow from the product's design system (video-shotcraft core principle #2). Extract the brand's colour tokens, typography and spacing from `brand.json` and re-skin every shot card accordingly.

## 3. Shot library (124 cards, 150 shots)

Browse all shots: https://vincentwei1021.github.io/video-shotcraft/library.html

Cards live in `vendor/video-shotcraft/references/shots/<category>/`. Demo implementations in `vendor/video-shotcraft/demos/<category>/<card>/`.

| Category | Cards | Best for |
|---|---|---|
| Opening & Brand | 11 | Brand intros, logo reveals |
| UI Entrance | 22 | Product page showcases, feature grids |
| Camera & Space | 13 | Product close-ups, exploded views |
| Data & Metrics | 9 | Stats, unit-sold counters, price reveals |
| Typography | 25 | Headlines, claim cards, key takeaways |
| Light & Emphasis | 23 | Spotlight hero, feature highlights |
| Transitions | 19 | Between segments |
| Rhythm & Montage | 8 | Fast-cut sequences |
| Interaction | 13 | Feature demos, before/after |
| Outro | 7 | CTA, logo resolve |

To use a card: read its full `.md` file + the demo TSX source. Never implement from the card name alone — the demo source has tuned parameters (easing, timing ratios, mask timing, known-pitfall workarounds) that the card description summarises but does not fully specify.

## 4. Production modes

| Mode | When | Flow |
|---|---|---|
| **Template (Ink Press)** | Want a proven structure fast | Read `vendor/video-shotcraft/template/TEMPLATE.md`, swap brand assets |
| **Free creation** | Full creative control, agent-driven | Read `vendor/video-shotcraft/references/pipeline.md`, stages 0-7 |
| **Co-creation** | Human approves direction at checkpoints | Read `vendor/video-shotcraft/references/guided-free-creation.md` |

All three modes output: final MP4 (1920x1080 or 1080x1920), Remotion project source, and optionally a Motion Workbench session and JianYing export.

## 5. Rendering via Python bridge

```bash
# Render a full promo from a props JSON
python scripts/shotcraft_render.py render \
  --composition BrandPromo --props work/promo_props.json --output renders/promo.mp4

# Render a single shot card to transparent MOV (for overlay in render_batch.py)
python scripts/shotcraft_render.py shot \
  --card spotlight-hero-card --props work/shot_props.json \
  --output work/motion/spotlight.mov --transparent

# Render a keyframe for review
python scripts/shotcraft_render.py still \
  --composition BrandPromo --props work/promo_props.json --output work/keyframe.png
```

## 6. Integration with existing pipeline

**As overlay source for Reels:** Render a shot card to transparent MOV, then use it in `render_batch.py` the same way `motion.py` outputs are used — as an overlay clip at a specific timestamp.

**As standalone promo:** Full Remotion render -> `sound_design.py` for SFX -> `check_brand.py` on all text -> QA.

**SFX sourcing:** Use `scripts/sfx_source.py` (Freesound search/download) instead of or alongside the local `assets/sfx/` library. See the `sound-design` skill.

**Beat sync:** For music-driven promos, run `scripts/beat_sync.py analyze` on the BGM first, then use the beat grid to time all cuts and motion.

## 7. DTC Engine rules (always apply)

- One brand per batch. Load `brand-rules` first.
- Never invent claims, statistics or reviews.
- Prices from `prices.json`, never typed.
- Product images: real pack shots, never AI-generated.
- Run `sync-qa` on every final file.
- Run `check_brand.py` on all visible text.
- SS Clinic: Educational mode by default (no clinic CTA, offer or testimonial).
- Never write API keys into the repo.
- Log the run: `python scripts/run_log.py start <batch> --workflow promo`.

## 8. QA

After rendering, run the standard DTC Engine QA chain:
1. `scripts/check_brand.py` — text compliance
2. `scripts/check_layout.py` — safe zones (adapt for 16:9 if not vertical)
3. `scripts/check_sync.py` — audio/video sync
4. Visual review: contact sheet of key frames
5. For music-driven promos: `scripts/beat_sync.py verify` (cut-point error <= 3 frames)

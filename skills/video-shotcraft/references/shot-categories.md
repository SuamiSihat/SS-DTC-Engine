# Shot card categories

Quick reference for the 124 shot recipe cards. Browse with previews at:
https://vincentwei1021.github.io/video-shotcraft/library.html

Card sources: `vendor/video-shotcraft/references/shots/<category>/`
Demo code: `vendor/video-shotcraft/demos/<category>/<card>/`

## Opening & Brand (11 shots)
Logo reveals, brand intros, text-as-mask effects.
Good for: batch openers, brand moments in promos.

## Typography & Title Cards (25 shots)
Flying words, word tunnels, kinetic text, stacked headlines.
Good for: hook text, claim cards, key messages, stat callouts.

## UI Entrance & Showcase (22 shots)
Card stacks, fan deals, row embeds, grid reveals.
Good for: product page showcases, feature grids, app screenshots.

## Camera & Space (13 shots)
Orbit, exploded view, parallax, dolly, zoom-through.
Good for: product close-ups, 3D feel, depth-of-field hero shots.

## Data & Metrics (9 shots)
Axis rescale, counter roll, chart builds, metric reveals.
Good for: "15,000 units sold" counters, stat cards, before/after metrics.

## Interaction & Feature Demo (13 shots)
Theme ripple, palette swap, click-through demos, toggle animations.
Good for: feature walkthroughs, UI interactions, mode switches.

## Transitions (19 shots)
Card flock, morph, wipe, flash, glitch, push.
Good for: between segments, topic changes, energy shifts.

## Rhythm & Montage (8 shots)
Paparazzi flash, rapid-fire crops, beat-synced cuts.
Good for: fast-cut sequences, social proof montages, energy builds.

## Light & Emphasis (23 shots)
Spotlight sweep, glow pulse, lens flare, shimmer.
Good for: hero product moments, price reveals, CTA emphasis.

## Outro (7 shots)
Input morph, logo assemble, chat-box resolve, fade-to-brand.
Good for: endings, CTA cards, brand sign-offs.

## Using a card in the DTC Engine

1. Find the card name in the Gallery or this list
2. Read the full card: `vendor/video-shotcraft/references/shots/<category>/<card>.md`
3. Read the demo TSX: `vendor/video-shotcraft/demos/<category>/<card>/`
4. Adapt to brand colours/fonts from `brands/<slug>/brand.json`
5. Render via `scripts/shotcraft_render.py`

Never implement from the card name alone. The demo source has calibrated parameters.

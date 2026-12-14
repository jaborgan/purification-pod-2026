# A Day in the Purification Pod — 90s animated vector infomercial

A **1 minute 30 second** low-fi, vector-based animated infomercial of a routine
day in a regenerative ecological society, built around an algae–plant
purification sleeping pod.

## Files

| File | Purpose |
|---|---|
| `purification_pod_day.svg` | **The infomercial.** Single self-contained animated SVG, 1280×720, 90 s timeline. Open in any browser — plays once, then use the player below to replay. |
| `poster/` | **A1 research poster** (594×841 mm vector PDF + SVG twin + generator): headline, hero blueprint, challenge, process, impact, references. [PDF](poster/purification_pod_poster.pdf) |
| `player.html` / `index.html` | Fullscreen player wrapper with a replay button (serves the SVG at native aspect; `index.html` is the GitHub Pages entry). |
| `chinampa_future_vector.html` | Alternate standalone piece: **Chinampa Future — a day with the purification sleeping pod** (self-contained SMIL-animated SVG, 90 s clock). [Direct link](chinampa_future_vector.html). |
| `generate_infomercial.py` | Deterministic generator that produces the SVG (all scene timing in one place). |
| `render_check.py` | QA-only wireframe rasterizer used to verify scene layout (not needed to watch). |
| `qa/*.png` | Layout check frames, one per scene. |

## How to watch

**Public shareable link (project submission):**
https://jaborgan.github.io/purification-pod-2026/

Served by GitHub Pages via `.github/workflows/deploy-pages.yml` (deploys on
every push to `main`, or manually via *Run workflow*). One-time setup:
*Settings → Pages → Build and deployment → Source: GitHub Actions.*

Locally: open `index.html` (or `purification_pod_day.svg`) in any browser —
the 90-second timeline starts on load.

## Design constraints honored

- **No generated voice, no generated video.** The medium is pure vector
  animation (SVG + CSS keyframes).
- **Minimal compute:** no JavaScript, no raster frames, no video decode.
  Only compositor-cheap properties animate (opacity, transform,
  stroke-dashoffset). File size ≈ 78 KB. A single browser tab playing this is
  near-idle compared to video playback.
- **Subtitles:** simple black text on a white band at the bottom, 14 timed
  explanation cues synced to the scenes.
- **3D-appearing vector objects:** isometric-ish shading (dome habitat,
  cutaway pod, mulch basin layers, skylight light shaft, cast shadows).

## Timeline (90 s)

| Time | Scene | Subtitle gist |
|---|---|---|
| 0:00–0:08 | Title — dawn over chinampa lake, dome habitat | A routine day in a regenerative society |
| 0:08–0:20 | Homecoming — walking figure carries the work kitchen's scrap crock to the dome | The scrap crock comes home |
| 0:20–0:34 | Kitchen loop — three-bin compost (greens+browns → hot pile → curing), worm bin, and greywater: solids trap → mulch basin (reeds/canna/cattail) → subsurface to fruit tree | Compost cures 2+ months; reeds finish the cleaning |
| 0:34–0:48 | Settling in — pod cutaway: algae liquid, mucilage membrane band, cilantro bed, settling cone → clay sump, nopal pre-filter ring, living air wall, bamboo duct | Membrane binds microplastics; cilantro pulls lead/pesticides |
| 0:48–1:02 | Night shift — intake stack (nopal mash/cilantro/charcoal/sand/gravel/river stone), thermal siphon (no pump) to the chinampa planter bed, cooled return, oxygen to headspace, settling sump | The loop runs itself |
| 1:02–1:10 | Morning — skylight beam, sleeper sits up, bioluminescent jars dim | Skylight ends the night cycle |
| 1:10–1:20 | Upkeep — forking the hot pile, wheelbarrow of cured compost to beds, sealed sump catch (heavy metals, never composted) | Daily upkeep and safe sealing |
| 1:20–1:30 | The morning cup — clay water filter cutaway (gravel/sand/charcoal/cilantro), drips into cup, low-flame kettle, seated sip; end card | Purify by living with the water, not against it |

All technical content (mucilage membrane, cilantro bioaccumulation, nopal
cladode pre-filter, thermal siphon, three-bin compost rules, greywater mulch
basin, sealed heavy-metal sump catch, clay-pot filtration) is drawn directly
from the provided research slides.

## Regenerating

```bash
python3 generate_infomercial.py   # writes purification_pod_day.svg + player.html
```

Editing scene timing: adjust the `scene(a, b, ...)` and `timed(a, b, ...)`
call ranges (seconds) — keyframes are computed automatically against the 90 s
master clock (`DUR`).

## If a real video file is ever needed (not generated here)

Any screen recorder or `ffmpeg` with `x11grab`/`gdigrab` can capture the
browser playing the SVG; the animation itself stays CPU-light. Nothing in
this package renders video automatically, per the low-resource requirement.

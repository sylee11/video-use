---
name: stickman-badminton-v4
description: >-
  End-to-end production pipeline to convert real badminton match footage (Singles 1v1 or Doubles 2v2)
  into high-retention 9:16 Stickman Badminton V4 short-form videos for TikTok, YouTube Shorts, and Reels
  using Manim Community Edition, 2.5D shuttlecock elevation physics, Stylized Realistic 4-layer audio,
  thumbnails, and bilingual (EN + VI) TikTok titles.
---

# Stickman Badminton V4 Production Skill

Use this skill whenever the user provides a source badminton video (e.g., `input/<match>.mp4`) and asks to create a Stickman Badminton V4 video, thumbnail, and TikTok titles.

## Core Architecture & Reusable Modules

Never rewrite the engine from scratch. Reuse the tested modules in this workspace:

| Module | Purpose |
|---|---|
| `v3/rig.py` | Shared `StickmanRigV3` with strict bone-length invariants, continuous `facing_x` (no 1-frame flips), `hip_twist` + `shoulder_twist`, and full Smash / Dive Save / Split-step / Miss-reach poses. |
| `v3/objects.py` | 4-part mobile-readable `BadmintonRacket` (handle, shaft + T-joint, frame, 3×3 string bed), `1.28x` feathered `Shuttlecock`, and `build_court()` with embedded subtle `STICKMAN BADMINTON` floor logo. |
| `v3/physics.py` | Decoupled 2.5D `ShuttlePhysics` with aerodynamic drag, floor double-bounce (`IN`), and `ground_position` + `height_z` shadow projection. |
| `v3/match_controller.py` | Singles (1v1) causal `MatchController` & `TimeWarp`. |
| `v3/doubles_controller.py` | Doubles (2v2) causal `DoublesMatchController` with Front–Back / Side-by-Side rotation and automatic Y-sorted Z-order. |
| `v2/camera.py` | Decoupled `CameraController` with 9:16 safe-area clamping (`zoom >= 0.80`) and damped micro-shake. |
| `v3/audio_engine.py` | Clean 4-layer `StylizedBadmintonAudio` (Ambient `-34 dB`, dry shot-specific contacts, minimal Jump/Land foley, selective Crowd Ooh & clean ending applause, True Peak `<= -1.0 dBTP`). |
| `v4/story_engine.py` | Short-form V4 storytelling template: Frame-0 Action Hook, Blue vs Red 2-team identity, 3-shot camera plan, `StoryFormat` presets, and `WOULD YOU SAVE THIS?` + `LIKE & FOLLOW` outro. |
| `./stickman-v4` (`v4/cli.py`) | CLI wrapper for `analyze`, `render`, and `titles`. |

## Mandatory Output Organization (1 Video = 1 Folder)

Always write all outputs for `input/<name>.mp4` into **`output/<name>/`**:
- `output/<name>/source_overview.jpg` — Contact sheet of real source footage
- `output/<name>/analysis.md` — Real match breakdown (never invent fake rallies)
- `output/<name>/preview_v4.mp4` & `preview_v4_review.jpg` — 10s preview for visual review
- `output/<name>/final_v4.mp4` & `final_v4_review.jpg` — Production `1080×1920 @ 30 FPS`, H.264 + AAC Stereo `<= -1.0 dBTP`
- `output/<name>/thumbnail_v4.png` — `1080×1920` high-CTR vertical cover
- `output/<name>/tiktok_titles.md` — Bilingual English + Vietnamese TikTok captions & hashtags

## Step-by-Step Workflow

### Step 1 — Analyze Real Source Video
Run the CLI analyzer to inspect resolution/FPS/duration and generate the overview contact sheet:
```bash
./stickman-v4 analyze input/<name>.mp4 --name <name>
```
Read `output/<name>/source_overview.jpg` (and extract a finer 1–2 FPS climax sheet if needed) to identify:
- Singles (1v1) vs Doubles (2v2).
- Real player jersey colors (map to Royal Blue `#2563EB` vs Crimson Red `#E63946` for instant 9:16 readability).
- Exact shot sequence, full-court positions (tight net, mid-court, deep back baseline, wide sidelines), and real point winner.
- Save findings to `output/<name>/analysis.md`.

### Step 2 — Author Match Timeline with Full-Court Coverage & 2.5D Height
Use realistic full-court coordinates (never cluster players only in mid-court):
- **Tight net**: Near `y ∈ [-0.85, -1.25]`, Far `y ∈ [1.10, 1.50]`
- **Deep back baseline**: Near `y ∈ [-4.40, -4.85]`, Far `y ∈ [3.85, 4.30]`
- **Wide sidelines**: Near `|x| ∈ [1.65, 2.45]`, Far `|x| ∈ [1.45, 1.95]`

Use distinct 2.5D `apex_boost` elevation profiles (rendered automatically with court ground shadow):
- **Net drop**: `apex_boost = 0.45–0.55`, `drag = 0.40–0.44`
- **Flat drive**: `apex_boost = 0.60–0.75`, `drag = 0.36–0.40`
- **High clear / lift**: `apex_boost = 2.55–2.90`, `drag = 0.50–0.52`
- **Jump smash**: `apex_boost = 0.08–0.15`, `drag = 0.20–0.24`

### Step 3 — Apply V4 Short-Form Retention Structure (30–35s)
1. **Frame-0 Action Hook (`0.0s – 2.2s`)**: Start immediately in mid-action on the best Dive Save or Jump Smash (NO white frame, NO static title screen) with a high-contrast pill (`NO WAY HE SAVED THAT!` / `WHAT A SMASH!`) without spoiling the final winner.
2. **Setup → Build-up → Climax → Payoff**: Wide Shot → Medium Shot → Action Close-up (`zoom >= 0.80`), ending with clear visual proof of the winning point (opponent `miss_reach` + floor double-bounce + `IN` tag).
3. **Snappy Ending (`3.5–4.0s`)**: Winners celebrate + 1 engagement CTA (`WOULD YOU SAVE THIS?`) + pulsing red heart `LIKE & FOLLOW`.

### Step 4 — Render Preview & Visually Verify
Render `preview_v4.mp4` first and visually inspect `preview_v4_review.jpg`:
- Verify Frame 0 has immediate action (no blank frame).
- Verify players use full court depth (net to baseline) with zero clipping or leg-pinching.
- Verify shuttlecock contact aligns pixel-perfectly with racket head and ground shadow reflects shot height.

### Step 5 — Render Final 1080×1920, Audio Check, Thumbnail & Titles
Render production video, thumbnail, and bilingual TikTok titles:
```bash
./stickman-v4 render --name <name> --mode all --format impossible_saves
./stickman-v4 titles <name> --format impossible_saves
```
Verify audio True Peak is strictly **`<= -1.0 dBTP`** via `ffmpeg -i output/<name>/final_v4.mp4 -af "ebur128=peak=true" -f null -` and visually inspect `final_v4_review.jpg` and `thumbnail_v4.png` before delivery.

---
name: stickman-badminton-v5
description: >-
  End-to-end production pipeline to convert real badminton match footage (Singles 1v1 or Doubles 2v2,
  single or multi-rally) into broadcast-grade 9:16 Stickman Badminton V5 short-form videos for TikTok,
  YouTube Shorts, and Reels using Manim Community Edition, the Minimalist Pro BWF Arena (3-tier stands,
  reactive crowd, grounded perspective courtside & stadium advertising), 2.5D shuttlecock physics with
  pinpoint contact sparks, 4.0–4.5s 2-beat Action Hook, seamless loopability, 4-layer Stylized Realistic
  Audio (<= -1.0 dBTP), high-CTR V5 vertical thumbnails, and bilingual (EN + VI) post titles.
---

# Stickman Badminton V5 Production Skill

Use this skill whenever the user provides a source badminton video (e.g., `input/<match>.mp4`) and asks to create a **Stickman Badminton V5** video, thumbnail, and social post titles.

Always run Python/Manim using the workspace environment **`./.manim-env/bin/python`** and **`./.manim-env/bin/manim`** (Manim CE v0.22.1 — zero Docker, zero `sudo apt`).

---

## Core V5 Architecture & Reusable Modules

Never rewrite the engine from scratch. Reuse and compose the tested V5 + V3 modules:

| Module | Purpose |
|---|---|
| `v5/theme.py` | Centralized `PALETTE` — Royal Stadium Blue (`#094A8A`), Emerald Green BWF Court (`#179B50` / `#1BA657`), Yellow net posts (`#FACC15`), high-contrast White stickmen (`#FFFFFF`), Team A Coral Red (`#FF4D5A`) vs Team B Sky Blue (`#38BDF8`), white-gold shuttlecock. |
| `v5/environment.py` | `build_stadium_background()` (3 stepped spectator stand tiers, seat rows, stair aisles, ceiling LED truss + spotlight cones), `build_reactive_crowd(t_sim, excitement_times)` (subtle bobbing spectator silhouettes at climax moments), and `build_pro_court()` (2-tone Emerald PVC court with subtle mat seams, spotlight pool, embedded `STICKMAN BADMINTON` floor logos, yellow net posts & bases, minimalist umpire high-chair). |
| `v5/advertising.py` | Centralized, perspective-accurate courtside & stadium branding separated from court rendering: `BRANDS` (`BADMINTON PRO`, `SMASH ARENA`, `COURT MASTER`, `RALLY SPORTS`), `CourtPerspective` (`rail_x(y)`, `depth_scale(y)`), `DEFAULT_AD_LAYOUT`, `build_courtside_advertising()` (grounded far/near baseline LED boards, perspective sideline A-boards with net/umpire gaps, 4-corner beveled connectors), and `build_stadium_branding()` (Tier-2 fascia ribbon + overhead scoreboard). |
| `v5/rig_v5.py` | `StickmanRigV5`, `POSES_V5` (including exhausted `defeat_slump`), `build_racket_v5`, `build_shuttlecock_v5`, and `DoublesMatchControllerV5` (2.5D shuttle ground shadow, pinpoint white-gold **contact spark** on every hit, smash spotlight flash, floor `IN` ripple + tag). |
| `v5/scenes_v5.py` | Reusable V5 scene helpers (`_add_arena_with_crowd`, `make_arena_pill`, `make_v5_rigs`), `V5_CourtPreview` (full-court QA snapshot), and reference V5 scenes. |
| `v5/render_test6_v5.py` | Full-match multi-rally V5 production template (4.2s 2-beat Hook + Rally 1 + Rally 2 + Winner Payoff & Seamless Loop + High-CTR V5 Thumbnail). |
| `v3/audio_engine.py` | 4-layer `StylizedBadmintonAudio` (Ambient `-34 dB`, dry shot-specific contacts, minimal Jump/Land foley, selective Crowd Ooh & clean ending applause). Always mux with `volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled` to guarantee True Peak `<= -1.0 dBTP`. |
| `v2/camera.py` | Decoupled `CameraController` with 9:16 safe-area clamping (`zoom >= 0.80`) and damped micro-shake. |

---

## Mandatory Output Organization (1 Video = 1 Folder)

Always write all outputs for `input/<name>.mp4` into **`output/<name>/`** (never overwrite other matches or V1–V4 folders):
- `output/<name>/input_overview.jpg` — Full-video contact sheet of source footage
- `output/<name>/rally1_detail.jpg` (and `rally2_detail.jpg`, etc.) — High-density rally breakdown sheets
- `output/<name>/final_v5.mp4` — Production `1080×1920 @ 30 FPS`, H.264 + AAC Stereo (`<= -1.0 dBTP`)
- `output/<name>/final_v5_review.jpg` — 24-frame verification grid of the rendered video
- `output/<name>/thumbnail_v5.png` — `1080×1920` High-CTR V5 vertical cover
- `output/<name>/titles_v5.md` — Bilingual (VI + EN) TikTok / YouTube Shorts / Reels titles, captions, hashtags & pinned comments

---

## Step-by-Step V5 Production Workflow

### Step 1 — Inspect & Analyze Source Match (`input/<name>.mp4`)
1. Probe duration, resolution, FPS, and audio with `ffprobe`.
2. Extract an overview contact sheet (`output/<name>/input_overview.jpg`) across the entire video, then extract 0.8–1.0 FPS detail sheets for **every active rally** in the source video (skipping slow-mo replays / dead walks between points).
3. Identify:
   - Singles (1v1) vs Doubles (2v2).
   - Every rally's real shot sequence, court depth (tight net, mid-court, deep baseline, wide sidelines), climax Jump Smashes / Dive Saves, and real point winner.
   - Default to including **all active rallies** from the source video unless the user explicitly asks for a highlight cut.

### Step 2 — Choreograph Full-Court Movement & 2.5D Shuttle Physics
Use the verified V5 9:16 full-court coordinate budget (`frame_width=9.0`, `frame_height=16.0`):
- **Near Court (Team A — Coral Red)**:
  - Tight net: `y ∈ [-0.85, -1.25]` | Deep back baseline: `y ∈ [-4.40, -4.85]` | Wide sidelines: `|x| ∈ [1.65, 2.45]`
- **Far Court (Team B — Sky Blue)**:
  - Tight net: `y ∈ [1.10, 1.50]` | Deep back baseline: `y ∈ [3.85, 4.30]` | Wide sidelines: `|x| ∈ [1.45, 2.15]`

Assign realistic 2.5D elevation (`apex_boost`) & aerodynamic `drag` per shot type:
- **Tight net drop**: `apex_boost = 0.45–0.55`, `drag = 0.40–0.44`
- **Flat drive**: `apex_boost = 0.58–0.72`, `drag = 0.36–0.40`
- **High clear / defensive lift**: `apex_boost = 2.45–2.85`, `drag = 0.50–0.52`
- **Jump smash**: `apex_boost = 0.08–0.12`, `drag = 0.20–0.22`

### Step 3 — V5 Retention Structure & Seamless Loopability
1. **Extended 4.0–4.5s Action Hook (`V5_<Name>_Hook`)**:
   - Start immediately at **Frame 0** mid-action (zero blank frames) showing a **2-beat climax sequence**:
     - Beat 1 (`0.0s – 1.65s`): Airborne Jump Smash launch + golden impact burst.
     - Beat 2 (`1.65s – 3.60s`): Camera tracks across the net to the Impossible Full-Stretch Dive Save in smooth slow-mo (`NO WAY HE SAVED THAT!`).
     - Beat 3 (`3.60s – 4.20s`): Pull out to full arena → straight into Rally 1.
   - Never spoil the final winner in the Hook.
2. **Full Match Rallies (`V5_<Name>_Rally1`, `V5_<Name>_Rally2`, ...)**:
   - Wire `_add_arena_with_crowd(self, t_sim_fn, excitement_times=...)` so the 3-tier crowd reacts subtly after each smash, dive save, and winning point.
   - Use clean top pills (`RALLY 1`, `RALLY 2 • MATCH POINT`, `MONSTER SMASH!`, `STILL ALIVE!`) at `y = 6.45` (strictly clear of the far baseline LED boards).
   - End each rally with clear visual proof: opponent dive-miss + golden floor ripple + `IN` tag.
3. **Payoff + CTA + Seamless Loop (`V5_<Name>_Ending`, ~3.4s)**:
   - Winners celebrate (`celebrate_rise → celebrate_peak`), losing diver slumps exhausted (`defeat_slump`) beside the settled `IN` shuttle.
   - Stack UI cleanly above the far baseline LED boards:
     - `TEAM RED WINS!` or `TEAM BLUE WINS!` at `y = 7.38`
     - `WOULD YOU SAVE THIS?` at `y = 6.64`
     - Dark-capsule `[heart] LIKE & FOLLOW` at `y = 6.02`
   - **No blank fade-out**: end with a snappy `0.55s` whip-zoom (`FadeOut(ui_group)` + camera move/zoom) matching the **exact Frame-0 camera framing of `V5_<Name>_Hook`** for a seamless TikTok/Shorts/Reels loop.

### Step 4 — High-CTR V5 Vertical Thumbnail (`output/<name>/thumbnail_v5.png`)
Build `V5_<Name>_Thumbnail(MovingCameraScene)` matching the actual match climax:
- Enlarged hero rigs (`1.06–1.12` near, `0.86–0.92` far) with `camera.frame.set(width=9.0 * 0.97).move_to([0.0, 0.15, 0.0])`.
- Studio dark top scrim (`y = 5.62..8.82`) placed **behind** players & headline so text never clashes with stadium fascia or dims the smash impact flash.
- 3D drop-shadowed headline (`badge` at `y = 7.45`, Line 1 white at `y = 6.66`, Line 2 gold at `y = 5.95`), blazing pinpoint smash flash + 14-ray golden burst + tapered comet trail + `1.92x` shuttlecock + golden target ring around diving defender's racket + bottom hook bar (`STICKMAN BADMINTON • WHO WINS?` at `y = -5.68`).

### Step 5 — Render, Quality Audit & Bilingual Titles
1. Render thumbnail + all scenes at `1080×1920 @ 30 FPS`, synthesize synchronized 4-layer Stylized Realistic Audio across Hook + all Rallies, mux H.264 + AAC Stereo, and generate `output/<name>/final_v5_review.jpg`.
2. **Mandatory Verification before delivery**:
   - Run `ffmpeg -i output/<name>/final_v5.mp4 -af "ebur128=peak=true" -f null - 2>&1 | tail -n 14` and verify **True Peak `<= -1.0 dBTP`**.
   - Visually inspect `output/<name>/thumbnail_v5.png` and `output/<name>/final_v5_review.jpg` via `read_file`:
     - Zero blank Frame-0 or blank final frame.
     - Grounded perspective advertising on all 4 sides & 4 corners (no floating shapes, no line/player overlap).
     - Clear contact points, readable shuttlecock, zero UI pill overlap.
3. Write bilingual **Vietnamese + English** TikTok / YouTube Shorts / Reels titles, captions, hashtags, and pinned comments into `output/<name>/titles_v5.md`.

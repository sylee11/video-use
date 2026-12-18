---
name: stickman-badminton-v5
description: >-
  Convert real badminton match footage (input/<name>.mp4, singles or doubles, one or many rallies)
  into a 9:16 "Stickman Badminton V5" short (1080x1920 @ 30 FPS, H.264 + AAC) with Manim CE, plus a
  high-CTR vertical thumbnail and bilingual (VI + EN) TikTok / Shorts / Reels titles. Use when the user
  asks for a stickman badminton video, "video v5", or a V5 render/thumbnail/titles for an input clip.
---

# Stickman Badminton V5 — Claude production skill

Turns `input/<name>.mp4` into `output/<name>/final_v5.mp4` + `thumbnail_v5.png` + `titles_v5.md`.
Everything is composed from the tested V5 engine in `v5/` (plus `v3/` audio + controller, `v2/` camera).
**Never rewrite the engine** — write one new script `v5/render_<name>_v5.py` that copies
`v5/render_test6_v5.py` and only changes the choreography, pills, camera keyframes and texts.

## Environment

- Python / Manim: `./.manim-env/bin/python` and `./.manim-env/bin/manim` (Manim CE 0.22.1). No Docker, no `sudo`.
- `ffmpeg` / `ffprobe` on PATH.
- Run the build from the repo root: `./.manim-env/bin/python -m v5.render_<name>_v5`.
  A full 4-scene render takes several minutes → run it with Bash `run_in_background: true` and wait for the notification.
- If the user names a file that does not exist (e.g. `test5.mp4`), `ls input/` and pick the closest match, then say so in the reply.

## Engine map (reuse, don't edit unless fixing a real bug)

| Module | What you use from it |
|---|---|
| `v5/theme.py` | `PALETTE` — Team A **Coral Red** `team_a_accent` (near court), Team B **Sky Blue** `team_b_accent` (far court), `vfx_gold`, `ui_pill_dark`, `mono_font`. |
| `v5/environment.py` | `build_stadium_background()`, `build_reactive_crowd(t_sim, excitement_times)`, `build_pro_court()` → `(floor_layer, net_layer)`. |
| `v5/advertising.py` | Perspective courtside LED boards + stadium branding (already wired into the arena helper). |
| `v5/rig_v5.py` | `StickmanRigV5`, `POSES_V5` (incl. `smash_contact`, `dive_reach`, `defense_low`, `ready`, `celebrate_rise/peak`, `defeat_slump`), `build_shuttlecock_v5`, `DoublesMatchControllerV5` (shuttle shadow, contact sparks, `IN` ripple). |
| `v5/scenes_v5.py` | `_add_arena_with_crowd(scene, t_sim_fn, excitement_times=...)`, `make_arena_pill(text, bg_color, y_pos)`, `make_v5_rigs()`. |
| `v3/doubles_controller.py` | `DoublesShot(t_contact, hitter, hitter_pos, hitter_facing, shot_type, apex_boost, drag, partner_pos=None, t_floor_land=None, floor_pos=None, loser_diver=None, loser_miss_pos=None, loser_miss_facing=1.0)`; shot_type ∈ `clear, lunge_right, lunge_left, defense_block, smash, dive_save`. `ctrl.extract_stylized_audio_events(scene_real_offset=...)`. |
| `v3/match_controller.py` | `SlowMoWindow(t0, t1, stretch_factor)`, `CausalTrack`, `TrackPoint` (for the Ending). |
| `v3/audio_engine.py` | `AudioEvent(t, kind, pan, shot_type=...)` and the V3 4-layer SFX (used by `v5/audio_v5.py`). Don't call its `render()` for new videos: the user found SFX-only audio boring. |
| `v5/audio_v5.py` | **Default audio.** `RetentionAudioV5(...).render_v5(events, total, wav, plan)`: V3 SFX + original synthesised music bed (ducked under every hit) + crowd bed + riser / tick / crash / whoosh / victory stinger, driven by a `MusicPlan`. `map_sim_events_to_hook(ctrl, HOOK_SEGMENTS)` times the Hook SFX. `LOUDNORM_AF` for the mux. |
| `v2/camera.py` | `CameraController(keyframes=[CameraKeyframe(t, (x, y), zoom)], shakes=[CameraShake(...)])` — keep `zoom >= 0.80`. |
| `v5/render_test6_v5.py` | **The template**: Hook + Rally1 + MainStory (Rally2) + Ending + Thumbnail + `build_all()` (render, concat, audio, mux, review grid). |

Players: `A1`, `A2` = near court (Team A, red), `B1`, `B2` = far court (Team B, blue).
**Singles:** the engine has no singles controller. Copy `SinglesMatchControllerV5` from `v5/render_test7_v5.py`
(a subclass in the script, no engine edit): centred `SIDE_BASE` for A1/B1, partners parked off-court, and
`build_players_z_sorted` draws only A1/B1. Shots alternate strictly A1 ↔ B1; set `loser_diver` to A1 or B1;
in the Ending and Thumbnail only build A1/B1. `v5/render_test7_v5.py` is the singles template.
Map the real teams onto these colours by court side, not by jersey colour, and say which real team became which colour in `analysis.md`.

## Output folder (1 video = 1 folder)

Write everything for `input/<name>.mp4` into `output/<name>/` and never overwrite other matches or older V1–V4 files:

- `input_overview.jpg` — contact sheet across the whole source
- `rally1_detail.jpg`, `rally2_detail.jpg`, … — 0.8–1.0 fps sheets per active rally
- `analysis_v5.md` (or `analysis.md` if none exists yet) — metadata, team mapping, shot-by-shot breakdown, winner; don't overwrite an older version's analysis
- `final_v5.mp4` — 1080×1920 @ 30 FPS, H.264 + AAC stereo, True Peak ≤ −1.0 dBTP
- `final_v5_review.jpg` — 24-frame verification grid
- `thumbnail_v5.png` — 1080×1920
- `titles_v5.md` — VI + EN titles, captions, hashtags, pinned comment

## Workflow

### 1. Analyse the source

```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of default=nw=1 input/<name>.mp4
# overview: ~24 frames across the clip
ffmpeg -y -i input/<name>.mp4 -vf "fps=24/<dur>,scale=270:-1,drawtext=text='%{pts\:flt}s':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=6x4" -frames:v 1 output/<name>/input_overview.jpg
# per rally: 1 fps between rally start/end
ffmpeg -y -ss <t0> -to <t1> -i input/<name>.mp4 -vf "fps=1,scale=270:-1,drawtext=...,tile=6x5" -frames:v 1 output/<name>/rally1_detail.jpg
```

Look at every sheet with the **Read** tool (it displays images). Identify: singles vs doubles; each active rally
(skip replays, walk-backs, crowd shots); per rally the shot sequence, court depth (net / mid / baseline / sideline),
climax smashes and dive saves, and the real point winner. Include **all active rallies** unless the user asks for a highlight.
If an earlier `output/<name>/analysis.md` exists, reuse it but re-check against the sheets.

### 2. Choreograph (9:16 frame: width 9.0, height 16.0)

Court coordinate budget:

- Near court (Team A, red): tight net `y ∈ [-0.85, -1.25]`, deep baseline `y ∈ [-4.40, -4.85]`, wide `|x| ∈ [1.65, 2.45]`
- Far court (Team B, blue): tight net `y ∈ [1.10, 1.50]`, deep baseline `y ∈ [3.85, 4.30]`, wide `|x| ∈ [1.45, 2.15]`

Shot physics:

| Shot | apex_boost | drag |
|---|---|---|
| Tight net drop | 0.45–0.55 | 0.40–0.44 |
| Flat drive | 0.58–0.72 | 0.36–0.40 |
| High clear / lift | 2.45–2.85 | 0.50–0.52 |
| Jump smash | 0.08–0.12 | 0.20–0.22 |

Spacing between consecutive contacts: ~1.2–1.5 s for clears/lifts, ~0.8–1.0 s after a smash.
The final shot of each rally carries `t_floor_land`, `floor_pos` (inside the opponent court) and `loser_diver` / `loser_miss_pos`.
`sim_duration` ≈ `t_floor_land + 1.5`. Add `SlowMoWindow`s (factor 1.8–2.1, 0.4 s wide) around climax smashes and saves,
and `excitement_times` for the crowd at smash / save / point times.
Condense long real rallies to ~20–32 s of sim time while keeping the real order of shots and the real winner.

### 3. Structure (scenes in `v5/render_<name>_v5.py`, class prefix `V5_<Name>_`)

1. **Hook (~7.5 s = 4 music bars; the user found 4.2 s too short)** — template: `V5_Test7_Hook` + `HOOK_SEGMENTS` in
   `v5/render_test7_v5.py`. One bar = 56 frames @ 30 fps (BPM ≈ 128.57) so beats and the rally start land on whole frames.
   Frame 0 already mid-action, no blank frames.
   - Beat 1 (bar 1): airborne jump smash + golden burst.
   - Beat 2 (bar 2): camera tracks across the net to the dive save in slow-mo, pill like `NO WAY HE SAVED THAT!`.
   - Beat 3 (bar 3): the save floats back up, the attacker winds up and leaps again (riser in the audio).
   - Beat 4 (~1.33 s): **freeze-frame cliffhanger** just before the next contact, slow push-in, pill `WHAT HAPPENS NEXT?`
     (ticking + suspense drone in the audio).
   - Beat 5 (16 frames): whip back to the full arena; the rally starts on the downbeat.
   Never show the final winning contact or landing in the hook (the leap without the hit is fine).
   Drive every segment from `HOOK_SEGMENTS` so the scene and `map_sim_events_to_hook` share one timeline.
   Hook pill position: `y = 6.25` only works when the smasher is on the **near** court. If the smasher is on the
   **far** court (raised racket reaches y ≈ 6.5) or Beat 2 pans down to the near court (top edge drops to ≈ 5.7),
   put the hook pill at `y = -5.85` instead (test7).
2. **Rally scenes** (`Rally1`, `Rally2`/`MainStory`, …) — pills at `y = 6.45` only (`RALLY 1`, `RALLY 2 • MATCH POINT`,
   `MONSTER SMASH!`, `STILL ALIVE!`, `POINT: TEAM RED!`). End each rally with opponent miss + gold floor ripple + `IN`.
3. **Ending (~3.4 s)** — winners `celebrate_rise → celebrate_peak`, losing diver `defeat_slump` next to the settled shuttle
   (same `floor_pos` as the winning shot). UI: `TEAM RED WINS!` / `TEAM BLUE WINS!` at `y = 7.38`, a question CTA at `y = 6.64`,
   heart `LIKE & FOLLOW` capsule at `y = 6.02`. Finish with a 0.55 s whip-zoom (`FadeOut(ui_group)` + camera move)
   to **exactly** the Hook's Frame-0 framing (same width and center) for a seamless loop.

### 4. Thumbnail (`V5_<Name>_Thumbnail`)

Hero rigs scaled 1.06–1.12 (near) / 0.86–0.92 (far), `camera.frame.set(width=9.0*0.97).move_to([0, 0.15, 0])`,
dark top scrim (`y ≈ 5.6–8.8`) added before players and text, badge at `y = 7.45`, white line 1 at `6.66`,
gold line 2 at `5.95` (drop-shadowed), smash flash + 14-ray burst + tapered trail + 1.92× shuttle + gold ring on the
defender's racket, footer `STICKMAN BADMINTON • WHO WINS?` at `y = -5.68`. Headline must match this match's real climax.
The badge box has a **fixed width (5.35)**: keep its text ≤ ~19 characters (e.g. `30s MARATHON RALLY!`) or it overflows.
Headline lines: ≤ ~13 characters each at font 52–58.
Render with `manim -s -r 1080,1920 v5/render_<name>_v5.py V5_<Name>_Thumbnail` and copy the PNG from
`media/images/render_<name>_v5/` to `output/<name>/thumbnail_v5.png`.

### 5. Build, verify, write titles

1. `build_all()` renders the scenes at `-r 1080,1920 --fps 30`, concats them, builds audio events
   (hook events + `ctrl.extract_stylized_audio_events(scene_real_offset=<sum of earlier scene durations>)` per rally),
   renders `RetentionAudioV5` with a `MusicPlan` (copy `build_music_plan` from `v5/render_test7_v5.py`), muxes with
   `-af LOUDNORM_AF -c:a aac -b:a 192k` (≈ −14.5 LUFS, true peak ≈ −1.2 dBTP on test7), and writes the review grid.
   `MusicPlan` per video:
   - Hook: `full` from 0 + crash at 0, riser over bar 3, `tick` during the freeze, whoosh at the hook end.
   - Rally: crash on the downbeat, then `groove`; crash accents on early smashes.
   - Each climax smash: riser over the ~2.8 s before it, 0.15 s `silent` right before contact, `full` after.
   - Winning smash: `silent` from just before contact to landing + 0.3 s, then `stinger` + `victory`.
   - Last 0.55 s: `full` + whoosh, so the loop back to the Hook matches its energy.
   - `swell` the crowd at saves and the win.
   Update every path and scene name (`media/videos/render_<name>_v5/1920p30/...`).
2. Verify before reporting done:
   - `ffmpeg -i output/<name>/final_v5.mp4 -af "ebur128=peak=true" -f null - 2>&1 | tail -n 14` → True Peak ≤ −1.0 dBTP.
     `limit=0.84` can still land at −0.9 dBTP (happened on test55). If it does, remux without re-rendering:
     `ffmpeg -y -i final_v5.mp4 -i audio_final_v5.wav -map 0:v -map 1:a -c:v copy -af "volume=2.0dB,alimiter=limit=0.80:attack=1:release=30:level=disabled" -c:a aac -b:a 192k -shortest _fix.mp4`
     (≈ −1.8 dBTP), then set `limit=0.80` in the script too. On test7, `0.80` still gave −0.4 dBTP: alimiter
     limits sample peaks, not true (inter-sample) peaks, and AAC adds overshoot. Step down (`0.75` → `0.70`) until
     it passes; `0.70` gave −1.3 dBTP with no audible loudness change (−21 LUFS).
     **zsh:** write `${L}` not `$L` before `:a…` in a loop (`$L:a` is a zsh path modifier and breaks the filter).
   - With `LOUDNORM_AF` the old alimiter notes above don't apply; just confirm I ≈ −14 LUFS and True Peak ≤ −1.0 dBTP.
   - Hits must stay on top of the music: for each contact, peak (30 ms after) vs RMS of 50–300 ms before should be
     ≥ ~9 dB (test7: median 16 dB, min 9.4 dB).
   - Loop check: extract frame 0 and the last frame side by side; the court framing must be identical.
   - `ffprobe` → 1080×1920, 30 fps, h264 + aac stereo.
   - Read `final_v5_review.jpg` and `thumbnail_v5.png`: no blank first/last frame, ads grounded on all sides,
     shuttle readable at contacts, no pill overlaps, correct winner text.
   - Fix and re-render any failure; report honestly what was and wasn't checked.
3. Write `output/<name>/titles_v5.md`: 🇻🇳 Vietnamese and 🇬🇧 English sections, each with 3 title options,
   caption, hashtags, and a pinned comment question.

## Reply to the user

List the files in `output/<name>/`, final duration, scene breakdown, True Peak value, and any deviation from the
source match (e.g. condensed shots, colour mapping). Reply in the user's language.

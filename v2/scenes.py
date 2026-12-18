"""
v2/scenes.py — Stickman Badminton V2.0 Scenes (38.0s Total Storytelling Arc).

Structure:
- V2_Opening       (0.0s  -  2.0s,  2.0s)
- V2_Rally         (2.0s  - 14.0s, 12.0s)
- V2_Smash         (14.0s - 21.0s,  7.0s)  [8-phase continuous smash + slow-mo contact]
- V2_DefensiveSave (21.0s - 32.0s, 11.0s)  [7-phase dive save + finishing smash]
- V2_Ending        (32.0s - 38.0s,  6.0s)  [natural celebration + clean outro]
"""

import os
import sys
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
from manim import *

from v2 import ACCENT_GOLD, ACCENT_RED, BG_COLOR, INK_BLACK, MONO_FONT, SUBTLE_GRAY
from v2.animation_engine import CharacterTrack, Keyframe, RallyCoordinator, ShotSpec
from v2.camera import CameraController, CameraKeyframe, CameraShake
from v2.objects import build_court, build_shuttlecock
from v2.rig import POSES_V2, StickmanRig

# Exact 9:16 coordinate frame (9 units wide x 16 units tall)
config.frame_width = 9.0
config.frame_height = 16.0


def make_rigs():
    rig_a = StickmanRig(scale=1.05, accent_color=None, stroke_w=5.4)
    rig_b = StickmanRig(scale=0.82, accent_color=ACCENT_RED, stroke_w=5.2)
    return rig_a, rig_b


def make_transient_tag(text: str, color: str = INK_BLACK) -> Text:
    t = Text(text, font=MONO_FONT, font_size=28, color=color, weight=BOLD)
    t.move_to(np.array([0.0, 6.45, 0.0]))
    return t


# ─────────────────────────────────────────────────────────────────────────────
# 1. OPENING (0.0s – 2.0s, real duration = 2.0s)
# ─────────────────────────────────────────────────────────────────────────────
class V2_Opening(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs()
        court = build_court()

        title = Text("STICKMAN BADMINTON", font=MONO_FONT, font_size=44, color=INK_BLACK, weight=BOLD)
        title.move_to(UP * 6.45)
        underline = Line(LEFT * 3.0, RIGHT * 3.0, color=ACCENT_RED, stroke_width=4.0).next_to(title, DOWN, buff=0.16)

        pA = rig_a.build_mobject(np.array([-0.4, -3.3, 0.0]), POSES_V2["ready"], facing=1)
        pB = rig_b.build_mobject(np.array([0.5, 2.7, 0.0]), POSES_V2["overhead_prep"], facing=-1)

        self.play(FadeIn(court), Write(title), Create(underline), run_time=0.8)
        self.play(FadeIn(pA, shift=UP * 0.2), FadeIn(pB, shift=DOWN * 0.2), run_time=0.6)
        self.play(FadeOut(title, underline), run_time=0.6)


# ─────────────────────────────────────────────────────────────────────────────
# 2. RALLY (2.0s – 14.0s, real duration = 12.0s)
# Continuous 6-shot rally matching input/test.mp4 without any beat snaps.
# ─────────────────────────────────────────────────────────────────────────────
class V2_Rally(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs()
        court = build_court()
        self.add(court)

        track_a = CharacterTrack(rig_a, [
            Keyframe(0.0,  (-0.4, -3.3), "ready",            1, "smooth"),
            Keyframe(1.1,  (0.4,  -2.9), "run_a",            1, "smooth"),
            Keyframe(2.0,  (1.2,  -2.4), "lunge_front",      1, "decel"),
            Keyframe(2.8,  (0.5,  -2.9), "ready",            1, "smooth"),
            Keyframe(3.9,  (-0.3, -2.5), "run_b",            1, "smooth"),
            Keyframe(5.0,  (-1.1, -1.8), "lunge_left",       1, "decel"),
            Keyframe(6.0,  (-1.3, -1.7), "lunge_left",       1, "smooth"),
            Keyframe(7.1,  (-0.4, -2.8), "ready",            1, "smooth"),
            Keyframe(8.5,  (-1.1, -3.1), "run_a",            1, "smooth"),
            Keyframe(10.0, (-1.6, -3.2), "lunge_left",       1, "decel"),
            Keyframe(11.1, (-0.8, -3.3), "run_b",            1, "smooth"),
            Keyframe(12.0, (-0.3, -3.4), "ready",            1, "smooth"),
        ])

        track_b = CharacterTrack(rig_b, [
            Keyframe(0.0,  (0.5,  2.7), "overhead_prep",    -1, "smooth"),
            Keyframe(0.25, (0.5,  2.7), "overhead_contact", -1, "accel"),
            Keyframe(0.9,  (0.3,  2.4), "overhead_follow",  -1, "decel"),
            Keyframe(1.9,  (0.1,  2.3), "ready",            -1, "smooth"),
            Keyframe(3.0,  (-0.3, 1.9), "run_a",            -1, "smooth"),
            Keyframe(4.0,  (-0.6, 1.5), "lunge_front",      -1, "decel"),
            Keyframe(5.2,  (0.2,  2.1), "side_step",         1, "smooth"),
            Keyframe(6.6,  (0.9,  2.4), "run_b",             1, "smooth"),
            Keyframe(8.0,  (1.4,  2.5), "lunge_front",       1, "decel"),
            Keyframe(9.4,  (0.6,  2.6), "ready",            -1, "smooth"),
            Keyframe(11.0, (0.7,  2.7), "overhead_prep",    -1, "smooth"),
            Keyframe(12.0, (0.8,  2.7), "overhead_contact", -1, "accel"),
        ])

        shots = [
            ShotSpec(0.25, 2.00, "B", apex_boost=1.9, drag=0.50),
            ShotSpec(2.00, 4.00, "A", apex_boost=1.4, drag=0.55),
            ShotSpec(4.00, 6.00, "B", apex_boost=1.1, drag=0.45),
            ShotSpec(6.00, 8.00, "A", apex_boost=1.5, drag=0.55),
            ShotSpec(8.00, 10.0, "B", apex_boost=1.8, drag=0.55),
            ShotSpec(10.0, 12.0, "A", apex_boost=2.1, drag=0.50),
        ]

        coord = RallyCoordinator(track_a, track_b, shots)
        t = ValueTracker(0.0)

        cam = CameraController([
            CameraKeyframe(0.0,  (0.0,  0.0), 1.00),
            CameraKeyframe(4.0,  (-0.15, 0.2), 0.96),
            CameraKeyframe(8.0,  (0.15, 0.1), 0.96),
            CameraKeyframe(12.0, (0.0,  0.0), 1.00),
        ])
        cam.attach(self.camera.frame, t)

        pB_mob = always_redraw(lambda: track_b.build_at(t.get_value()))
        pA_mob = always_redraw(lambda: track_a.build_at(t.get_value()))
        sh_mob = always_redraw(lambda: coord.build_shuttle_and_vfx(t.get_value()))

        self.add(pB_mob, pA_mob, sh_mob)

        # Transient title "RALLY" shown once (0.2s - 2.0s)
        tag = make_transient_tag("RALLY", SUBTLE_GRAY)
        self.play(t.animate.set_value(0.5), FadeIn(tag, shift=DOWN * 0.12), run_time=0.5, rate_func=linear)
        self.play(t.animate.set_value(1.8), run_time=1.3, rate_func=linear)
        self.play(t.animate.set_value(2.3), FadeOut(tag), run_time=0.5, rate_func=linear)
        self.play(t.animate.set_value(12.0), run_time=9.7, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# 3. SMASH (14.0s – 21.0s, real duration = 7.0s)
# Full 8-phase Smash: Preparation -> Jump -> Body Rotation -> Racket Accel
# -> Contact (brief slow-mo + zoom + impact + trail) -> Follow-through
# -> Landing -> Recovery
# ─────────────────────────────────────────────────────────────────────────────
class V2_Smash(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs()
        court = build_court()
        self.add(court)

        # Simulation time runs 0.0 -> 6.4s; brief slow-mo on [2.55, 3.05] adds +0.60s -> 7.0s real!
        track_a = CharacterTrack(rig_a, [
            Keyframe(0.00, (-0.3, -3.4), "ready",         1, "smooth"),
            Keyframe(0.85, (0.0,  -3.5), "run_a",         1, "smooth"),
            Keyframe(1.50, (0.2,  -3.6), "smash_prep",    1, "smooth"),  # 1. Preparation
            Keyframe(2.00, (0.22, -3.5), "smash_jump",    1, "decel"),   # 2. Jump
            Keyframe(2.35, (0.24, -3.4), "smash_rotate",  1, "smooth"),  # 3. Body Rotation
            Keyframe(2.62, (0.25, -3.35),"smash_accel",   1, "accel"),   # 4. Racket Accel
            Keyframe(2.80, (0.26, -3.3), "smash_contact", 1, "accel"),   # 5. Contact!
            Keyframe(3.40, (0.28, -3.2), "smash_follow",  1, "decel"),   # 6. Follow-through
            Keyframe(3.95, (0.30, -3.15),"smash_land",    1, "decel"),   # 7. Landing
            Keyframe(4.60, (0.10, -3.1), "smash_recover", 1, "smooth"),  # 8. Recovery
            Keyframe(5.50, (-0.6, -2.8), "run_b",         1, "smooth"),
            Keyframe(6.40, (-1.2, -2.5), "lunge_left",    1, "decel"),
        ])

        track_b = CharacterTrack(rig_b, [
            Keyframe(0.00, (0.8,  2.7), "overhead_contact", -1, "smooth"),
            Keyframe(0.70, (0.4,  2.6), "overhead_follow",  -1, "decel"),
            Keyframe(1.60, (0.0,  2.6), "ready",            -1, "smooth"),
            Keyframe(2.70, (-0.1, 2.6), "defense_low",      -1, "smooth"),
            Keyframe(3.65, (-0.1, 2.6), "defense_block",    -1, "accel"),
            Keyframe(4.60, (-0.3, 2.5), "ready",            -1, "smooth"),
            Keyframe(6.40, (-0.5, 2.6), "ready",            -1, "smooth"),
        ])

        shots = [
            ShotSpec(0.00, 2.80, "B", apex_boost=1.85, drag=0.45),
            ShotSpec(2.80, 3.65, "A", apex_boost=0.35, drag=0.25, is_smash=True),
            ShotSpec(3.65, 6.40, "B", apex_boost=1.80, drag=0.55),
        ]

        coord = RallyCoordinator(track_a, track_b, shots)
        t = ValueTracker(0.0)

        cam = CameraController(
            keyframes=[
                CameraKeyframe(0.00, (0.0,  0.0), 1.00),
                CameraKeyframe(1.50, (0.1, -0.4), 0.94),
                CameraKeyframe(2.80, (0.15, -0.55), 0.84),  # Subtle zoom on smash contact
                CameraKeyframe(3.70, (0.0,  0.2), 0.90),
                CameraKeyframe(5.20, (0.0,  0.0), 1.00),
                CameraKeyframe(6.40, (0.0,  0.0), 1.00),
            ],
            shakes=[CameraShake(t_start=2.80, duration=0.30, amplitude=0.13)],
        )
        cam.attach(self.camera.frame, t)

        pB_mob = always_redraw(lambda: track_b.build_at(t.get_value()))
        pA_mob = always_redraw(lambda: track_a.build_at(t.get_value()))
        sh_mob = always_redraw(lambda: coord.build_shuttle_and_vfx(t.get_value()))
        self.add(pB_mob, pA_mob, sh_mob)

        tag = make_transient_tag("SMASH", ACCENT_RED)
        # 0.0 -> 1.55 (real 1.55s)
        self.play(t.animate.set_value(1.55), run_time=1.55, rate_func=linear)
        # 1.55 -> 2.55 (real 1.00s) with SMASH tag appearing during jump/rotation
        self.play(t.animate.set_value(2.05), FadeIn(tag, shift=DOWN * 0.1), run_time=0.50, rate_func=linear)
        self.play(t.animate.set_value(2.55), run_time=0.50, rate_func=linear)
        # BRIEF SLOW MOTION around Contact [2.55 -> 3.05] over 1.10s real time (+0.60s)
        self.play(t.animate.set_value(3.05), FadeOut(tag), run_time=1.10, rate_func=linear)
        # 3.05 -> 6.40 (real 3.35s) -> Total real time = 1.55 + 1.00 + 1.10 + 3.35 = 7.00s!
        self.play(t.animate.set_value(6.40), run_time=3.35, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# 4. DEFENSIVE DIVE SAVE & FINISHING SMASH (21.0s – 32.0s, real duration = 11.0s)
# Full 7-phase Dive Save: Run -> Plant Foot -> Launch -> Reach -> Contact
# (brief slow-mo + zoom + highlight) -> Landing -> Recovery -> Finishing Smash
# ─────────────────────────────────────────────────────────────────────────────
class V2_DefensiveSave(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs()
        court = build_court()
        self.add(court)

        # Simulation time 0.0 -> 10.0s; brief slow-mo on [2.15, 2.75] (+1.0s) -> 11.0s real!
        track_a = CharacterTrack(rig_a, [
            Keyframe(0.00, (-1.2, -2.5), "lunge_left",    1, "smooth"),
            Keyframe(1.00, (-0.4, -3.0), "ready",         1, "smooth"),
            Keyframe(2.60, (-0.1, -3.1), "ready",         1, "smooth"),
            Keyframe(4.10, (0.05, -3.2), "smash_prep",    1, "smooth"),
            Keyframe(4.70, (0.08, -3.0), "smash_jump",    1, "decel"),
            Keyframe(5.05, (0.10, -2.9), "smash_rotate",  1, "smooth"),
            Keyframe(5.30, (0.10, -2.85),"smash_accel",   1, "accel"),
            Keyframe(5.48, (0.10, -2.8), "smash_contact", 1, "accel"),   # Finishing Smash Contact!
            Keyframe(6.20, (0.05, -2.7), "smash_follow",  1, "decel"),
            Keyframe(6.85, (0.00, -2.7), "smash_land",    1, "decel"),
            Keyframe(7.80, (0.00, -2.8), "smash_recover", 1, "smooth"),
            Keyframe(10.0, (0.00, -2.8), "standing",      1, "smooth"),
        ])

        track_b = CharacterTrack(rig_b, [
            Keyframe(0.00, (-0.5, 2.6), "ready",         1, "smooth"),
            Keyframe(0.75, (0.15, 2.1), "dive_run",      1, "smooth"),  # 1. Run
            Keyframe(1.25, (0.55, 1.75),"dive_plant",    1, "decel"),   # 2. Plant Foot
            Keyframe(1.75, (0.80, 1.55),"dive_launch",   1, "accel"),   # 3. Launch
            Keyframe(2.20, (1.02, 1.48),"dive_reach",    1, "smooth"),  # 4. Reach
            Keyframe(2.45, (1.10, 1.45),"dive_contact",  1, "accel"),   # 5. Contact!
            Keyframe(3.45, (1.18, 1.45),"dive_land",     1, "decel"),   # 6. Landing
            Keyframe(4.55, (0.75, 1.95),"dive_recover", -1, "smooth"),  # 7. Recovery
            Keyframe(5.40, (0.15, 2.30),"defense_low",  -1, "smooth"),
            Keyframe(6.40, (-0.75,2.45),"lunge_left",   -1, "decel"),
            Keyframe(8.20, (-0.65,2.45),"smash_land",   -1, "smooth"),
            Keyframe(10.0, (-0.60,2.40),"standing",     -1, "smooth"),
        ])

        shots = [
            ShotSpec(0.00, 2.45, "A", apex_boost=1.05, drag=0.45),
            ShotSpec(2.45, 5.48, "B", apex_boost=2.40, drag=0.50, is_dive_save=True),
            ShotSpec(5.48, 6.55, "A", apex_boost=0.30, drag=0.22, is_smash=True, land_pos=(-1.60, 2.75)),
        ]

        coord = RallyCoordinator(track_a, track_b, shots)
        t = ValueTracker(0.0)

        cam = CameraController(
            keyframes=[
                CameraKeyframe(0.00, (0.0,  0.0), 1.00),
                CameraKeyframe(1.50, (0.35, 0.75), 0.90),
                CameraKeyframe(2.45, (0.55, 1.05), 0.82),  # Safe-area zoom on Dive Save contact
                CameraKeyframe(3.80, (0.20, 0.40), 0.92),
                CameraKeyframe(5.48, (0.0, -0.35), 0.86),  # Subtle zoom on Finishing Smash
                CameraKeyframe(6.70, (-0.25, 0.65), 0.90), # Follow shuttle landing
                CameraKeyframe(8.50, (0.0,  0.0), 1.00),
                CameraKeyframe(10.0, (0.0,  0.0), 1.00),
            ],
            shakes=[CameraShake(t_start=5.48, duration=0.32, amplitude=0.14)],
        )
        cam.attach(self.camera.frame, t)

        pB_mob = always_redraw(lambda: track_b.build_at(t.get_value()))
        pA_mob = always_redraw(lambda: track_a.build_at(t.get_value()))
        sh_mob = always_redraw(lambda: coord.build_shuttle_and_vfx(t.get_value()))

        # Subtle floor bounce ripple at point end (t >= 6.55)
        def _floor_ripple():
            dt = t.get_value() - 6.55
            if dt < 0.0 or dt > 0.90:
                return VGroup()
            p = dt / 0.90
            return Circle(
                radius=0.18 + 0.55 * p,
                color=ACCENT_RED,
                stroke_width=3.5 * (1.0 - p),
                stroke_opacity=1.0 - p,
            ).move_to(np.array([-1.60, 2.75, 0.0]))

        ripple_mob = always_redraw(_floor_ripple)
        self.add(pB_mob, pA_mob, ripple_mob, sh_mob)

        tag = make_transient_tag("CLIMAX", ACCENT_RED)
        # 0.0 -> 2.15 (real 2.15s) with transient CLIMAX tag
        self.play(t.animate.set_value(0.55), FadeIn(tag, shift=DOWN * 0.1), run_time=0.55, rate_func=linear)
        self.play(t.animate.set_value(1.65), run_time=1.10, rate_func=linear)
        self.play(t.animate.set_value(2.15), FadeOut(tag), run_time=0.50, rate_func=linear)

        # BRIEF SLOW-MOTION on Dive Save Reach -> Contact [2.15 -> 2.75] over 1.60s real (+1.0s)
        self.play(t.animate.set_value(2.75), run_time=1.60, rate_func=linear)
        # 2.75 -> 10.00 (real 7.25s) -> Total real = 2.15 + 1.60 + 7.25 = 11.00s!
        self.play(t.animate.set_value(10.00), run_time=7.25, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# 5. ENDING (32.0s – 38.0s, real duration = 6.0s)
# Smooth continuation from standing -> celebration -> clean outro.
# ─────────────────────────────────────────────────────────────────────────────
class V2_Ending(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs()
        court = build_court()
        self.add(court)

        track_a = CharacterTrack(rig_a, [
            Keyframe(0.0, (0.0, -2.8), "standing",       1, "smooth"),
            Keyframe(0.8, (0.0, -2.8), "celebrate_rise", 1, "smooth"),
            Keyframe(1.6, (0.0, -2.8), "celebrate_peak", 1, "decel"),
            Keyframe(4.5, (0.0, -2.8), "celebrate_peak", 1, "smooth"),
        ])
        track_b = CharacterTrack(rig_b, [
            Keyframe(0.0, (-0.6, 2.4), "standing", -1, "smooth"),
            Keyframe(4.5, (-0.5, 2.4), "standing", -1, "smooth"),
        ])

        t = ValueTracker(0.0)
        pB_mob = always_redraw(lambda: track_b.build_at(t.get_value()))
        pA_mob = always_redraw(lambda: track_a.build_at(t.get_value()))
        shuttle_rest = build_shuttlecock(np.array([-1.60, 2.75, 0.0]), np.array([0.0, -1.0, 0.0]))
        self.add(pB_mob, pA_mob, shuttle_rest)

        badge = Text("POINT  •  PLAYER A", font=MONO_FONT, font_size=38, color=INK_BLACK, weight=BOLD).move_to(UP * 6.35)
        sub = Text("STICKMAN BADMINTON  •  V2.0", font=MONO_FONT, font_size=21, color=ACCENT_RED, weight=BOLD).next_to(badge, DOWN, buff=0.20)

        self.play(t.animate.set_value(1.6), Write(badge), FadeIn(sub, shift=UP * 0.14), run_time=1.6)
        self.play(t.animate.set_value(4.5), run_time=2.9, rate_func=linear)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.0)
        self.wait(0.5)


# ─────────────────────────────────────────────────────────────────────────────
# EXACT REAL-TIME AUDIO EVENT TABLE (synced to milliseconds with scenes above)
# Offsets:
#   V2_Opening:       0.00s
#   V2_Rally:         2.00s
#   V2_Smash:        14.00s  (slow-mo [2.55, 3.05] stretched 0.50s -> 1.10s, scale=2.2x)
#   V2_DefensiveSave:21.00s  (slow-mo [2.15, 2.75] stretched 0.60s -> 1.60s, scale=2.667x)
#   V2_Ending:       32.00s
# ─────────────────────────────────────────────────────────────────────────────
AUDIO_EVENTS_V2 = [
    # V2_Rally (offset +2.00s)
    (2.25,  "hit",      0.15),
    (3.90,  "footstep", 0.30),
    (4.00,  "hit",      0.35),
    (5.85,  "footstep",-0.20),
    (6.00,  "hit",     -0.25),
    (7.90,  "footstep",-0.35),
    (8.00,  "hit",     -0.35),
    (9.85,  "footstep", 0.35),
    (10.00, "hit",      0.40),
    (11.85, "squeak",  -0.40),
    (12.00, "hit",     -0.45),

    # V2_Smash (offset +14.00s)
    (14.00, "hit",      0.25),
    (15.50, "footstep", 0.05),   # Preparation load
    (16.00, "squeak",   0.05),   # Jump launch
    (16.60, "whoosh",   0.00),   # Brief slow-mo enter
    # Contact at sim t=2.80 -> real = 14.0 + 2.55 + (2.80 - 2.55)*2.2 = 17.10s!
    (17.10, "smash",    0.10),
    # Landing at sim t=3.95 -> real = 14.0 + 3.95 + 0.60 = 18.55s
    (18.55, "footstep", 0.10),
    # B blocks at sim t=3.65 -> real = 14.0 + 3.65 + 0.60 = 18.25s
    (18.25, "hit",     -0.05),

    # V2_DefensiveSave (offset +21.00s)
    (21.00, "hit",     -0.30),   # A's net drop
    (22.25, "squeak",   0.25),   # B Plant Foot!
    (23.15, "whoosh",   0.30),   # Brief slow-mo on Dive Save
    # Dive contact at sim t=2.45 -> real = 21.0 + 2.15 + (2.45 - 2.15)*2.667 = 23.95s!
    (23.95, "hit",      0.35),
    # Dive landing at sim t=3.45 -> real = 21.0 + 3.45 + 1.00 = 25.45s
    (25.45, "footstep", 0.35),
    # Finishing Smash contact at sim t=5.48 -> real = 21.0 + 5.48 + 1.00 = 27.48s!
    (27.48, "smash",    0.05),
    # Shuttle lands on floor at sim t=6.55 -> real = 21.0 + 6.55 + 1.00 = 28.55s
    (28.55, "footstep",-0.40),

    # V2_Ending (offset +32.00s)
    (32.25, "victory",  0.00),
]

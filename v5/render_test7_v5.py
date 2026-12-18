"""
v5/render_test7_v5.py — Stickman Badminton V5 for input/test7.mp4 (Men's SINGLES, 1v1).

input/test7.mp4 = ONE continuous ~52s singles rally, won by the far-court player (black shirt, CHI Y J)
with a jump smash; 52-61s close-ups, 61-67s replay of the winning smash.

Scenes: V5_Test7_Hook (7.47s) + V5_Test7_MainStory (full rally) + V5_Test7_Ending (3.4s) + V5_Test7_Thumbnail.
Colour mapping: near player (white/orange) = Team A Coral Red (A1); far player (CHI Y J, winner) = Team B Sky Blue (B1).

Singles: the V5 engine only ships a doubles controller, so SinglesMatchControllerV5 below (a subclass, no engine edit)
centres the base stance and draws only A1 and B1; A2/B2 still get tracks but are never drawn.

Usage:
  ./.manim-env/bin/python -m v5.render_test7_v5
"""

import os
import shutil
import subprocess
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
from manim import *

from v2.camera import CameraController, CameraKeyframe, CameraShake
from v3.audio_engine import AudioEvent, StylizedBadmintonAudio
from v5.audio_v5 import LOUDNORM_AF, MusicPlan, RetentionAudioV5, map_sim_events_to_hook
from v3.doubles_controller import DoublesShot
from v3.match_controller import CausalTrack, SlowMoWindow, TrackPoint
from v3.objects import build_impact_burst, build_speed_lines
from v5.environment import (
    build_pro_court,
    build_reactive_crowd,
    build_stadium_background,
)
from v5.rig_v5 import DoublesMatchControllerV5, POSES_V5, StickmanRigV5, build_shuttlecock_v5
from v5.scenes_v5 import _add_arena_with_crowd, make_arena_pill, make_v5_rigs
from v5.theme import PALETTE

config.frame_width = 9.0
config.frame_height = 16.0

OUT_DIR = "output/test7"
MODULE = "render_test7_v5"
EXCITEMENT = (4.50, 18.80, 27.45, 31.10, 31.90, 34.15)

# Hook Frame-0 framing (the Ending whip-zooms back to exactly this for a seamless loop)
HOOK_W = 9.0 * 0.86
HOOK_C = np.array([-0.22, 0.30, 0.0])


class SinglesMatchControllerV5(DoublesMatchControllerV5):
    """1v1: centred base stances, only A1 and B1 are drawn."""

    SIDE_BASE = {
        "A1": (0.0,  -3.00),
        "A2": (3.80, -6.50),   # never drawn
        "B1": (0.0,   2.75),
        "B2": (3.80,  6.50),   # never drawn
    }
    VISIBLE = ("A1", "B1")

    def build_players_z_sorted(self, t_sim: float) -> VGroup:
        items = []
        for pid in self.VISIBLE:
            track = self.tracks[pid]
            pos, pose, fx = track.sample(t_sim)
            items.append((float(pos[1]), track.rig.build_mobject(pos, pose, fx)))
        items.sort(key=lambda pair: pair[0], reverse=True)
        return VGroup(*[m for _, m in items])


def build_test7_controller() -> tuple[SinglesMatchControllerV5, CameraController]:
    """28-shot singles rally from input/test7.mp4 (0 - 52s real, condensed to ~35.6s sim)."""
    rigs = make_v5_rigs()
    shots = [
        # 1. High serve, clears, early far Jump Smash, net exchange (0 - 12s real)
        DoublesShot(0.30,  "A1", (0.30,  -2.90),  1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(1.70,  "B1", (-0.40,  4.00), -1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(3.10,  "A1", (-1.40, -4.40), -1.0, "clear",         apex_boost=2.55, drag=0.50),
        DoublesShot(4.50,  "B1", (0.90,   3.95),  1.0, "smash",         apex_boost=0.10, drag=0.22),
        DoublesShot(5.35,  "A1", (1.70,  -2.70),  1.0, "defense_block", apex_boost=0.52, drag=0.42),
        DoublesShot(6.45,  "B1", (1.00,   1.30),  1.0, "lunge_right",   apex_boost=0.48, drag=0.42),
        DoublesShot(7.55,  "A1", (0.95,  -1.15),  1.0, "lunge_right",   apex_boost=2.55, drag=0.50),
        DoublesShot(8.95,  "B1", (-1.20,  4.00), -1.0, "clear",         apex_boost=2.65, drag=0.52),
        DoublesShot(10.35, "A1", (-1.60, -4.30), -1.0, "clear",         apex_boost=0.50, drag=0.42),
        DoublesShot(11.45, "B1", (-0.90,  1.30), -1.0, "lunge_left",    apex_boost=2.55, drag=0.50),
        # 2. Long baseline exchanges, near stretched wide left, far Jump Smash, near crouching dig (12 - 33s real)
        DoublesShot(12.85, "A1", (1.30,  -4.40),  1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(14.25, "B1", (1.30,   4.05),  1.0, "clear",         apex_boost=0.58, drag=0.38),
        DoublesShot(15.30, "A1", (2.10,  -3.20),  1.0, "lunge_right",   apex_boost=0.62, drag=0.38),
        DoublesShot(16.35, "B1", (-1.50,  2.60), -1.0, "lunge_left",    apex_boost=0.60, drag=0.38),
        DoublesShot(17.40, "A1", (-2.20, -2.80), -1.0, "lunge_left",    apex_boost=2.55, drag=0.50),
        DoublesShot(18.80, "B1", (0.80,   4.00),  1.0, "smash",         apex_boost=0.10, drag=0.22),
        DoublesShot(19.65, "A1", (1.60,  -2.40),  1.0, "defense_block", apex_boost=2.50, drag=0.50),
        DoublesShot(21.05, "B1", (-1.30,  4.05), -1.0, "clear",         apex_boost=2.65, drag=0.52),
        DoublesShot(22.45, "A1", (-1.30, -4.45), -1.0, "clear",         apex_boost=0.50, drag=0.42),
        DoublesShot(23.55, "B1", (-0.95,  1.25), -1.0, "lunge_left",    apex_boost=0.48, drag=0.42),
        # 3. Near Jump Smash, far block, climax far smash -> near full-stretch dive dig (34 - 50s real)
        DoublesShot(24.65, "A1", (-0.90, -1.20), -1.0, "lunge_left",    apex_boost=2.55, drag=0.50),
        DoublesShot(26.05, "B1", (1.20,   4.00),  1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(27.45, "A1", (1.10,  -4.45),  1.0, "smash",         apex_boost=0.10, drag=0.22),
        DoublesShot(28.30, "B1", (1.60,   2.60),  1.0, "defense_block", apex_boost=2.55, drag=0.50),
        DoublesShot(29.70, "A1", (-1.60, -4.30), -1.0, "clear",         apex_boost=2.55, drag=0.50),
        DoublesShot(31.10, "B1", (-1.10,  4.05), -1.0, "smash",         apex_boost=0.08, drag=0.20),
        DoublesShot(31.90, "A1", (-2.15, -2.50), -1.0, "dive_save",     apex_boost=2.60, drag=0.52),
        # 4. Winning far Jump Smash to the open right side -> near player stretches in vain -> IN (~51s real)
        DoublesShot(
            t_contact=33.35, hitter="B1", hitter_pos=(0.85, 3.95), hitter_facing=1.0,
            shot_type="smash", apex_boost=0.08, drag=0.20,
            t_floor_land=34.15, floor_pos=(1.95, -3.20),
            loser_diver="A1", loser_miss_pos=(1.30, -2.95), loser_miss_facing=1.0,
        ),
    ]
    slow = [
        SlowMoWindow(30.90, 31.30, stretch_factor=1.9),
        SlowMoWindow(31.70, 32.15, stretch_factor=2.1),
        SlowMoWindow(33.15, 33.55, stretch_factor=2.0),
    ]
    ctrl = SinglesMatchControllerV5(rigs, shots, sim_duration=35.60, slow_windows=slow)
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(4.50,  (0.15,  0.45), 0.88),   # early far smash
            CameraKeyframe(6.80,  (0.0,   0.0),  0.96),
            CameraKeyframe(17.40, (-0.30, -0.35), 0.90),  # near stretched wide left
            CameraKeyframe(18.80, (0.10,  0.40), 0.88),   # far smash
            CameraKeyframe(20.60, (0.0,   0.0),  0.96),
            CameraKeyframe(27.45, (0.15, -0.45), 0.87),   # near jump smash
            CameraKeyframe(29.20, (0.0,   0.0),  0.95),
            CameraKeyframe(31.10, (-0.22, 0.45), 0.84),   # climax far smash
            CameraKeyframe(31.90, (-0.45, -0.75), 0.83),  # near dive dig
            CameraKeyframe(33.35, (0.10,  0.40), 0.85),   # winning smash
            CameraKeyframe(34.25, (0.40, -0.70), 0.85),   # floor IN
            CameraKeyframe(35.10, (0.0,   0.0),  1.00),
            CameraKeyframe(35.60, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=4.50,  duration=0.20, amplitude=0.09),
            CameraShake(t_start=18.80, duration=0.20, amplitude=0.09),
            CameraShake(t_start=31.10, duration=0.26, amplitude=0.12),
            CameraShake(t_start=33.35, duration=0.30, amplitude=0.13),
        ],
    )
    return ctrl, cam


# Hook timeline (real seconds), shared by the scene and the audio plan. One bar = 56 frames @ 30 fps
# (BPM ~128.57) so every beat and the rally start land on whole frames: Hook = 4 bars = 224 frames.
FPS = 30
BAR = 56 / FPS            # 1.8667s
BPM = 240.0 / BAR         # ~128.57
HOOK_SEGMENTS = [
    # (real_start, real_end, sim_start, sim_end, rate_func)
    (0.0,       BAR,       30.40, 31.20, rate_functions.ease_in_out_sine),  # Beat 1: Blue jump smash
    (BAR,       2 * BAR,   31.20, 32.15, rate_functions.ease_out_cubic),    # Beat 2: Red full-stretch dive dig
    (2 * BAR,   3 * BAR,   32.15, 33.10, rate_functions.ease_in_out_sine),  # Beat 3: lift -> Blue leaps again
]
HOOK_DUR = 4 * BAR                     # 7.4667s
HOOK_FREEZE = (3 * BAR, HOOK_DUR - 16 / FPS)  # Beat 4: cliffhanger freeze-frame (no spoiler); Beat 5: 16-frame pull-out


class V5_Test7_Hook(MovingCameraScene):
    """7.47s 5-beat Action Hook: Blue jump smash -> Red dive dig -> Blue leaps again -> FREEZE 'WHAT HAPPENS NEXT?'."""
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, _ = build_test7_controller()
        t_sim = ValueTracker(HOOK_SEGMENTS[0][2])
        _add_arena_with_crowd(self, t_sim.get_value, excitement_times=EXCITEMENT)
        self.camera.frame.set(width=HOOK_W).move_to(HOOK_C)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        pill_dig = make_arena_pill("NO WAY HE GOT THAT!", bg_color=PALETTE.team_a_accent, y_pos=-5.85)
        pill_next = make_arena_pill("WHAT HAPPENS NEXT?", bg_color=PALETTE.ui_pill_dark, y_pos=-4.25)
        self.add(players, sh, pill_dig)

        quick_out = lambda t: min(1.0, t * 5.0)   # fade within the first 20% of a beat

        (r0, r1, _, s1, rf), (q0, q1, _, u1, qf), (w0, w1, _, v1, wf) = HOOK_SEGMENTS
        # Beat 1: Blue B1 leaps & smashes
        self.play(
            t_sim.animate.set_value(s1),
            self.camera.frame.animate.set(width=9.0 * 0.84).move_to(np.array([-0.28, 0.45, 0.0])),
            run_time=r1 - r0, rate_func=rf,
        )
        # Beat 2: track across the net to Red A1's full-stretch dive dig (slow-mo)
        self.play(
            t_sim.animate.set_value(u1),
            self.camera.frame.animate.set(width=9.0 * 0.81).move_to(np.array([-0.46, -0.80, 0.0])),
            run_time=q1 - q0, rate_func=qf,
        )
        # Beat 3: the dig floats back up, Blue B1 winds up and leaps for another smash
        self.play(
            t_sim.animate.set_value(v1),
            FadeOut(pill_dig, rate_func=quick_out),
            self.camera.frame.animate.set(width=9.0 * 0.84).move_to(np.array([0.45, 1.25, 0.0])),
            run_time=w1 - w0, rate_func=wf,
        )
        # Beat 4: freeze-frame cliffhanger, slow push-in
        self.play(
            FadeIn(pill_next, scale=0.88, rate_func=quick_out),
            self.camera.frame.animate.set(width=9.0 * 0.80).move_to(np.array([0.60, 1.55, 0.0])),
            run_time=HOOK_FREEZE[1] - HOOK_FREEZE[0], rate_func=rate_functions.ease_out_sine,
        )
        # Beat 5: whip back to the full arena -> rally starts on the downbeat
        self.play(
            FadeOut(pill_next),
            self.camera.frame.animate.set(width=9.0).move_to(ORIGIN),
            run_time=HOOK_DUR - HOOK_FREEZE[1], rate_func=rate_functions.ease_in_cubic,
        )


class V5_Test7_MainStory(MovingCameraScene):
    """The complete ~52s singles rally from input/test7.mp4."""
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, cam = build_test7_controller()

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())
        _add_arena_with_crowd(self, t_sim_fn, excitement_times=EXCITEMENT)

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set(width=width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(players, sh)

        pill_intro = make_arena_pill("52s SINGLES MARATHON", bg_color=PALETTE.ui_pill_dark, y_pos=6.45)
        pill_smash = make_arena_pill("MONSTER SMASH!", bg_color=PALETTE.team_b_accent, y_pos=6.45)
        pill_save = make_arena_pill("STILL ALIVE!", bg_color=PALETTE.team_a_accent, y_pos=6.45)
        pill_pt = make_arena_pill("POINT: TEAM BLUE!", bg_color=PALETTE.team_b_accent, y_pos=6.45)

        t_smash_real = ctrl.time_warp.sim_to_real(30.90)
        t_save_real = ctrl.time_warp.sim_to_real(31.85)
        t_pt_real = ctrl.time_warp.sim_to_real(34.15)
        total_real = ctrl.time_warp.real_duration

        self.play(t_real.animate.set_value(0.25), FadeIn(pill_intro, scale=0.90), run_time=0.25, rate_func=linear)
        self.play(t_real.animate.set_value(1.60), run_time=1.35, rate_func=linear)
        self.play(t_real.animate.set_value(1.90), FadeOut(pill_intro), run_time=0.30, rate_func=linear)

        self.play(t_real.animate.set_value(t_smash_real), run_time=max(0.2, t_smash_real - 1.90), rate_func=linear)
        self.play(t_real.animate.set_value(t_smash_real + 0.30), FadeIn(pill_smash, scale=0.88), run_time=0.30, rate_func=linear)
        self.play(t_real.animate.set_value(t_save_real - 0.25), run_time=max(0.25, t_save_real - t_smash_real - 0.55), rate_func=linear)
        self.play(t_real.animate.set_value(t_save_real), FadeOut(pill_smash), FadeIn(pill_save, scale=0.88), run_time=0.25, rate_func=linear)
        self.play(t_real.animate.set_value(t_save_real + 1.00), run_time=1.00, rate_func=linear)
        self.play(t_real.animate.set_value(t_save_real + 1.30), FadeOut(pill_save), run_time=0.30, rate_func=linear)

        self.play(t_real.animate.set_value(t_pt_real), run_time=max(0.2, t_pt_real - (t_save_real + 1.30)), rate_func=linear)
        self.play(t_real.animate.set_value(t_pt_real + 0.25), FadeIn(pill_pt, scale=0.88), run_time=0.25, rate_func=linear)
        self.play(t_real.animate.set_value(total_real - 0.30), run_time=max(0.3, total_real - 0.30 - (t_pt_real + 0.25)), rate_func=linear)
        self.play(t_real.animate.set_value(total_real), FadeOut(pill_pt), run_time=0.30, rate_func=linear)


class V5_Test7_Ending(MovingCameraScene):
    """TEAM BLUE WINS! + exhausted red slump by the IN shuttle + CTA + seamless loop to Hook Frame 0."""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        rigs = make_v5_rigs()
        t = ValueTracker(0.0)
        _add_arena_with_crowd(self, t.get_value, excitement_times=(0.0, 0.9))

        tr_b1 = CausalTrack(rigs["B1"], [
            TrackPoint(0.0, (0.40, 2.90), "standing",       1.0, "smooth"),
            TrackPoint(0.7, (0.40, 2.90), "celebrate_rise", 1.0, "smooth"),
            TrackPoint(1.4, (0.40, 2.90), "celebrate_peak", 1.0, "decel"),
            TrackPoint(3.4, (0.40, 2.90), "celebrate_peak", 1.0, "smooth"),
        ])
        tr_a1 = CausalTrack(rigs["A1"], [
            TrackPoint(0.0, (1.30, -2.95), "standing",     1.0, "smooth"),
            TrackPoint(1.0, (1.30, -2.90), "defeat_slump", 1.0, "decel"),
            TrackPoint(3.4, (1.30, -2.90), "defeat_slump", 1.0, "smooth"),
        ])
        p_grp = always_redraw(lambda: VGroup(tr_b1.build_at(t.get_value()), tr_a1.build_at(t.get_value())))
        shuttle_settled = build_shuttlecock_v5(np.array([1.95, -3.20, 0.0]), np.array([0.4, -1.0, 0.0]), scale=1.32)
        self.add(p_grp, shuttle_settled)

        win_pill = make_arena_pill("TEAM BLUE WINS!", bg_color=p.team_b_accent, y_pos=7.38)
        cta_pill = make_arena_pill("COULD YOU DIG THAT?", bg_color=p.ui_pill_dark, y_pos=6.64)
        heart = VGroup(
            Circle(radius=0.11, color=p.team_a_accent, fill_color=p.team_a_accent, fill_opacity=1.0).move_to(np.array([-0.088, 0.065, 0.0])),
            Circle(radius=0.11, color=p.team_a_accent, fill_color=p.team_a_accent, fill_opacity=1.0).move_to(np.array([0.088, 0.065, 0.0])),
            Polygon(
                np.array([-0.195, 0.025, 0.0]), np.array([0.195, 0.025, 0.0]), np.array([0.0, -0.195, 0.0]),
                color=p.team_a_accent, fill_color=p.team_a_accent, fill_opacity=1.0, stroke_width=1.0,
            ),
        )
        like_sub = Text("LIKE & FOLLOW", font=p.mono_font, font_size=21, color=p.ui_text_light, weight=BOLD)
        like_inner = VGroup(heart, like_sub).arrange(RIGHT, buff=0.18)
        like_bg = RoundedRectangle(
            corner_radius=0.12, width=like_inner.width + 0.50, height=0.44,
            fill_color=p.ui_pill_dark, fill_opacity=0.88, stroke_color=WHITE, stroke_width=1.0,
        )
        like_row = VGroup(like_bg, like_inner).move_to(np.array([0.0, 6.02, 0.0]))
        ui_group = VGroup(win_pill, cta_pill, like_row)

        self.play(
            t.animate.set_value(1.4),
            FadeIn(win_pill, scale=0.90),
            FadeIn(cta_pill, shift=DOWN * 0.10),
            FadeIn(like_row, shift=UP * 0.08),
            run_time=1.15,
        )
        self.play(t.animate.set_value(2.0), heart.animate.scale(1.22), run_time=0.40, rate_func=there_and_back)
        self.play(t.animate.set_value(3.0), run_time=1.20, rate_func=linear)
        # Seamless Loop: whip-zoom straight back to V5_Test7_Hook Frame-0!
        self.play(
            t.animate.set_value(3.4),
            FadeOut(ui_group),
            self.camera.frame.animate.set(width=HOOK_W).move_to(HOOK_C),
            run_time=0.55,
            rate_func=rate_functions.ease_in_out_cubic,
        )


class V5_Test7_Thumbnail(MovingCameraScene):
    """High-CTR V5 cover for test7: Blue far Jump Smash vs. Red near full-stretch dive (singles)."""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        bg = build_stadium_background()
        crowd = build_reactive_crowd(31.20, excitement_times=EXCITEMENT)
        floor_layer, net_layer = build_pro_court()
        self.add(bg, crowd, floor_layer, net_layer)

        rig_b = StickmanRigV5(scale=0.92, accent_color=p.team_b_accent, stroke_w=5.6)
        rig_a = StickmanRigV5(scale=1.10, accent_color=p.team_a_accent, stroke_w=5.8)
        pB1 = rig_b.build_mobject(np.array([0.70, 1.55, 0.0]), POSES_V5["smash_contact"], facing_x=1.0)
        pA1 = rig_a.build_mobject(np.array([-0.55, -2.35, 0.0]), POSES_V5["dive_reach"], facing_x=-1.0)

        contact_pt = pB1.racket_head_center
        dive_racket_pt = pA1.racket_head_center
        flight_vec = dive_racket_pt - contact_pt

        smash_glow = Circle(radius=1.30, fill_color=p.vfx_gold, fill_opacity=0.17, stroke_width=0).move_to(contact_pt)
        dive_glow = Circle(radius=1.20, fill_color=p.team_a_accent, fill_opacity=0.16, stroke_width=0).move_to(dive_racket_pt)

        slines = build_speed_lines(flight_vec, contact_pt + flight_vec * 0.45, opacity=0.72, color=p.vfx_gold, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.20, color=p.vfx_gold, max_radius=1.20, n_rays=14)
        pin_flash = Circle(radius=0.22, fill_color=WHITE, fill_opacity=0.96, stroke_width=0).move_to(contact_pt)

        sh_pos = contact_pt + flight_vec * 0.56
        trail = VGroup()
        n_seg = 10
        for i in range(n_seg):
            a = contact_pt + flight_vec * (0.56 * i / n_seg)
            b = contact_pt + flight_vec * (0.56 * (i + 1) / n_seg)
            frac = (i + 1) / n_seg
            trail.add(Line(a, b, color=p.vfx_gold, stroke_width=2.5 + 8.5 * frac, stroke_opacity=0.25 + 0.65 * frac))

        dive_streaks = VGroup(
            Line(np.array([0.45, -2.20, 0.0]), np.array([1.20, -2.25, 0.0]), color=WHITE, stroke_width=3.0, stroke_opacity=0.45),
            Line(np.array([0.50, -2.50, 0.0]), np.array([1.30, -2.53, 0.0]), color=p.team_a_accent, stroke_width=2.8, stroke_opacity=0.58),
        )
        target_ring = Circle(radius=0.50, color=p.vfx_gold, stroke_width=3.0, stroke_opacity=0.80).move_to(dive_racket_pt)
        shuttle = build_shuttlecock_v5(sh_pos, flight_vec, scale=1.92)

        scrim_layers = VGroup(
            Rectangle(width=10.0, height=2.95, fill_color="#031428", fill_opacity=0.90, stroke_width=0).move_to(np.array([0.0, 7.35, 0.0])),
            Rectangle(width=10.0, height=0.55, fill_color="#031428", fill_opacity=0.45, stroke_width=0).move_to(np.array([0.0, 5.62, 0.0])),
        )

        badge_bg = RoundedRectangle(
            corner_radius=0.14, width=5.35, height=0.52,
            fill_color=p.team_b_accent, fill_opacity=1.0, stroke_color=WHITE, stroke_width=1.6,
        ).move_to(np.array([0.0, 7.45, 0.0]))
        badge_sh = badge_bg.copy().set_fill("#020D1A", opacity=0.65).set_stroke(width=0).shift(DOWN * 0.07 + RIGHT * 0.06)
        badge_txt = Text("52s SINGLES RALLY!", font=p.mono_font, font_size=24, color=WHITE, weight=BOLD).move_to(badge_bg)

        def _shadow_text(txt: str, fsize: float, col: str, y: float) -> VGroup:
            fg = Text(txt, font=p.mono_font, font_size=fsize, color=col, weight=BOLD).move_to(np.array([0.0, y, 0.0]))
            sh = Text(txt, font=p.mono_font, font_size=fsize, color="#020D1A", weight=BOLD).move_to(np.array([0.07, y - 0.08, 0.0]))
            return VGroup(sh, fg)

        line1 = _shadow_text("MONSTER SMASH", 54, WHITE, 6.66)
        line2 = _shadow_text("vs. DIVE DIG!", 52, p.vfx_gold, 5.95)

        foot_txt = Text("STICKMAN BADMINTON  •  WHO WINS?", font=p.mono_font, font_size=20, color=WHITE, weight=BOLD)
        foot_bg = RoundedRectangle(
            corner_radius=0.14, width=foot_txt.width + 0.72, height=0.52,
            fill_color="#04172D", fill_opacity=0.92, stroke_color=p.vfx_gold, stroke_width=1.5,
        ).move_to(np.array([0.0, -5.68, 0.0]))
        foot_txt.move_to(foot_bg)

        self.camera.frame.set(width=9.0 * 0.97).move_to(np.array([0.0, 0.15, 0.0]))
        self.add(
            scrim_layers,
            smash_glow, dive_glow,
            pB1, slines, trail, burst, pin_flash,
            dive_streaks, pA1, target_ring, shuttle,
            badge_sh, badge_bg, badge_txt, line1, line2,
            foot_bg, foot_txt,
        )


def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def _ffprobe_dur(path: str) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        text=True,
    ).strip())


def build_music_plan(ctrl, hook_dur: float, rally_dur: float, total_dur: float) -> MusicPlan:
    """Music/cinematic plan aligned to the edit. Rally times = hook_dur + TimeWarp real time."""
    tw = ctrl.time_warp
    R = lambda t_sim: hook_dur + tw.sim_to_real(t_sim)
    plan = MusicPlan(bpm=BPM)

    # Hook: full groove from frame 0 -> riser into the leap -> ticking freeze -> whoosh into the rally
    plan.crash(0.0)
    plan.section(0.0, HOOK_FREEZE[0], "full")
    plan.riser(2 * BAR, HOOK_FREEZE[0])
    plan.section(HOOK_FREEZE[0], hook_dur, "tick")
    plan.swell(HOOK_SEGMENTS[1][0] + 0.7)
    plan.whoosh(hook_dur)

    # Rally: groove under the play, accents on the early smashes
    t_climax = R(31.10)
    t_final = R(33.35)
    t_land = R(34.15)
    plan.crash(hook_dur)
    plan.section(hook_dur, t_climax - 0.12, "groove")
    for t_s in (4.50, 18.80, 27.45):
        plan.crash(R(t_s))
    # Climax: riser -> a beat of silence -> smash lands on the drop -> full energy through the dig
    plan.riser(t_climax - 2.8, t_climax - 0.12)
    plan.section(t_climax - 0.12, t_climax + 0.03, "silent")
    plan.section(t_climax + 0.03, t_final - 0.12, "full")
    plan.crash(t_climax + 0.03)
    plan.swell(R(31.90) + 0.2)
    # Winning smash in silence -> landing -> victory stinger + applause
    plan.section(t_final - 0.12, t_land + 0.30, "silent")
    plan.stinger(t_land + 0.30)
    plan.swell(t_land + 0.4)
    plan.section(t_land + 0.30, total_dur - 0.55, "victory")
    # Ending whip-zoom back to Hook frame 0: return to hook energy for a seamless loop
    plan.section(total_dur - 0.55, total_dur, "full")
    plan.whoosh(total_dur)
    return plan


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    media = f"media/videos/{MODULE}/1920p30"

    # 1. Render thumbnail + Hook + full rally + Ending at 1080x1920 @ 30 FPS
    _run([manim_bin, "-s", "-r", "1080,1920", f"v5/{MODULE}.py", "V5_Test7_Thumbnail"])
    thumbs = sorted(
        (os.path.join(dp, f) for dp, _, fs in os.walk(f"media/images/{MODULE}") for f in fs if f.startswith("V5_Test7_Thumbnail") and f.endswith(".png")),
        key=os.path.getmtime,
    )
    shutil.copy(thumbs[-1], f"{OUT_DIR}/thumbnail_v5.png")

    scenes = ["V5_Test7_Hook", "V5_Test7_MainStory", "V5_Test7_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", f"v5/{MODULE}.py", *scenes])

    concat_file = f"{OUT_DIR}/concat_v5.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../{media}/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_v5.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    hook_dur = _ffprobe_dur(f"{media}/V5_Test7_Hook.mp4")
    rally_dur = _ffprobe_dur(f"{media}/V5_Test7_MainStory.mp4")
    total_dur = _ffprobe_dur(silent_mp4)

    # 2. Retention Audio V5: 4-layer SFX + synthesised music bed + crowd bed, synced to Hook + Rally + Ending
    ctrl, _ = build_test7_controller()
    events = sorted(
        map_sim_events_to_hook(ctrl, HOOK_SEGMENTS)
        + ctrl.extract_stylized_audio_events(scene_real_offset=hook_dur),
        key=lambda e: e.t,
    )
    plan = build_music_plan(ctrl, hook_dur, rally_dur, total_dur)
    wav = f"{OUT_DIR}/audio_final_v5.wav"
    RetentionAudioV5(applause_source_video="input/test2.mp4").render_v5(events, total_dur, wav, plan)

    out_mp4 = f"{OUT_DIR}/final_v5.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", LOUDNORM_AF,
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    os.remove(silent_mp4)

    # 3. 24-frame verification grid
    fps_sample = 24.0 / max(1.0, total_dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.75,tile=6x4",
        "-frames:v", "1", f"{OUT_DIR}/final_v5_review.jpg", "-loglevel", "error",
    ])

    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} (Hook={hook_dur:.2f}s, Total={total_dur:.2f}s) ===\n{info}")


if __name__ == "__main__":
    build_all()

"""
v5/render_test6claude_v5.py — Stickman Badminton V5 (Claude skill run) for input/test6.mp4.

input/test6.mp4 = Mixed Doubles, TWO active rallies, both won by the near-court pair (red shirts, China):
  - Rally 1 (0 - 25s real): far smashes -> red full-stretch dive save (~18.5s) -> red jump smash winner (~22s)
  - Rally 2 (37 - 68s real): 31s marathon; red jump smash -> blue far-right dive save at the net (~59s)
    -> red winning smash (~67s), both far players end on the floor.

Scenes: V5_Test6c_Hook (4.2s) + V5_Test6c_Rally1 + V5_Test6c_Rally2 + V5_Test6c_Ending (3.4s) + V5_Test6c_Thumbnail.
Colour mapping: real near pair (red, winners) = Team A Coral Red; real far pair (dark shirts) = Team B Sky Blue.

Usage:
  ./.manim-env/bin/python -m v5.render_test6claude_v5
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

OUT_DIR = "output/test6-claude"
MODULE = "render_test6claude_v5"
EXCITEMENT_R1 = (6.05, 15.65, 17.90, 18.75, 21.60, 22.45)
EXCITEMENT_R2 = (6.70, 17.05, 21.75, 22.55, 26.85, 27.70)

# Hook Frame-0 framing (the Ending whip-zooms back to exactly this for a seamless loop)
HOOK_W = 9.0 * 0.86
HOOK_C = np.array([0.22, -0.25, 0.0])


def build_rally1_controller() -> tuple[DoublesMatchControllerV5, CameraController]:
    """Rally 1 (0 - 25s real, 20 shots): far attacks, red dive save, red jump smash winner."""
    rigs = make_v5_rigs()
    shots = [
        # Serve, net exchange, mid-court drives (0 - 6s real)
        DoublesShot(0.30,  "A2", (0.30,  -1.20),  1.0, "lunge_right",   apex_boost=0.48, drag=0.42),
        DoublesShot(1.40,  "B1", (-0.40,  1.25), -1.0, "lunge_left",    apex_boost=0.46, drag=0.42),
        DoublesShot(2.50,  "A1", (-1.10, -1.55), -1.0, "lunge_left",    apex_boost=0.60, drag=0.38),
        DoublesShot(3.55,  "B2", (1.30,   2.10),  1.0, "lunge_right",   apex_boost=0.62, drag=0.38),
        DoublesShot(4.65,  "A2", (1.40,  -2.30),  1.0, "lunge_right",   apex_boost=2.55, drag=0.50),
        # Far smash, red counters, red stretched wide left (~10.4s real)
        DoublesShot(6.05,  "B1", (-1.30,  3.95), -1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(0.55, 1.20)),
        DoublesShot(6.90,  "A2", (1.60,  -2.80),  1.0, "defense_block", apex_boost=0.66, drag=0.40),
        DoublesShot(7.95,  "B2", (1.45,   1.95),  1.0, "lunge_right",   apex_boost=0.60, drag=0.38),
        DoublesShot(9.00,  "A1", (-2.10, -2.40), -1.0, "lunge_left",    apex_boost=2.55, drag=0.50),
        DoublesShot(10.40, "B2", (1.55,   4.00),  1.0, "clear",         apex_boost=2.65, drag=0.52),
        DoublesShot(11.80, "A2", (1.25,  -4.30),  1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(13.20, "B1", (-1.45,  3.90), -1.0, "clear",         apex_boost=0.62, drag=0.38),
        DoublesShot(14.25, "A1", (-1.50, -2.60), -1.0, "lunge_left",    apex_boost=2.55, drag=0.50),
        # Far smashes twice -> red full-stretch dive save (~18.5s real)
        DoublesShot(15.65, "B2", (1.40,   4.05),  1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(-0.55, 1.20)),
        DoublesShot(16.50, "A2", (1.55,  -2.70),  1.0, "defense_block", apex_boost=2.50, drag=0.50),
        DoublesShot(17.90, "B1", (-1.20,  3.85), -1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(0.60, 1.20)),
        DoublesShot(18.75, "A1", (-2.20, -2.20), -1.0, "dive_save",     apex_boost=2.60, drag=0.52),
        DoublesShot(20.20, "B2", (1.50,   3.95),  1.0, "clear",         apex_boost=2.60, drag=0.52),
        # Red jump smash winner (~22s real)
        DoublesShot(
            t_contact=21.60, hitter="A2", hitter_pos=(0.85, -4.40), hitter_facing=1.0,
            shot_type="smash", apex_boost=0.08, drag=0.20, partner_pos=(-0.60, -1.00),
            t_floor_land=22.45, floor_pos=(-1.90, 3.40),
            loser_diver="B1", loser_miss_pos=(-1.25, 3.10), loser_miss_facing=-1.0,
        ),
    ]
    slow = [
        SlowMoWindow(17.70, 18.10, stretch_factor=1.8),
        SlowMoWindow(18.55, 18.95, stretch_factor=2.0),
        SlowMoWindow(21.40, 21.80, stretch_factor=2.0),
    ]
    ctrl = DoublesMatchControllerV5(rigs, shots, sim_duration=24.00, slow_windows=slow)
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(6.05,  (-0.20, 0.45), 0.88),
            CameraKeyframe(8.50,  (0.0,   0.0),  0.96),
            CameraKeyframe(17.90, (-0.15, 0.40), 0.88),
            CameraKeyframe(18.75, (-0.45, -0.55), 0.84),  # red dive save
            CameraKeyframe(20.40, (0.0,   0.0),  0.94),
            CameraKeyframe(21.60, (0.15, -0.40), 0.86),   # winning smash
            CameraKeyframe(22.55, (-0.35, 0.70), 0.86),   # floor IN
            CameraKeyframe(24.00, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=6.05,  duration=0.20, amplitude=0.09),
            CameraShake(t_start=17.90, duration=0.22, amplitude=0.10),
            CameraShake(t_start=21.60, duration=0.26, amplitude=0.12),
        ],
    )
    return ctrl, cam


def build_rally2_controller() -> tuple[DoublesMatchControllerV5, CameraController]:
    """Rally 2 (37 - 68s real, 24 shots): marathon, red smash -> blue far-right dive save -> red winning smash."""
    rigs = make_v5_rigs()
    shots = [
        DoublesShot(0.30,  "A1", (-0.30, -1.20), -1.0, "lunge_left",    apex_boost=0.48, drag=0.42),
        DoublesShot(1.40,  "B2", (0.45,   1.25),  1.0, "lunge_right",   apex_boost=0.46, drag=0.42),
        DoublesShot(2.50,  "A2", (1.20,  -1.60),  1.0, "lunge_right",   apex_boost=2.55, drag=0.50),
        DoublesShot(3.90,  "B1", (-1.40,  4.00), -1.0, "clear",         apex_boost=2.65, drag=0.52),
        DoublesShot(5.30,  "A1", (-1.35, -4.35), -1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(6.70,  "B2", (1.45,   3.95),  1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(-0.55, 1.20)),
        DoublesShot(7.55,  "A2", (1.70,  -2.60),  1.0, "defense_block", apex_boost=0.64, drag=0.40),
        DoublesShot(8.60,  "B1", (-1.50,  2.40), -1.0, "lunge_left",    apex_boost=0.62, drag=0.38),
        DoublesShot(9.65,  "A1", (-1.60, -2.50), -1.0, "lunge_left",    apex_boost=0.62, drag=0.38),
        DoublesShot(10.70, "B2", (1.50,   2.60),  1.0, "lunge_right",   apex_boost=0.60, drag=0.38),
        DoublesShot(11.75, "A2", (1.15,  -1.15),  1.0, "lunge_right",   apex_boost=0.50, drag=0.42),
        DoublesShot(12.85, "B1", (-0.85,  1.25), -1.0, "lunge_left",    apex_boost=2.60, drag=0.52),
        DoublesShot(14.25, "A1", (-1.30, -4.40), -1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(15.65, "B2", (1.50,   4.05),  1.0, "clear",         apex_boost=2.65, drag=0.52),
        DoublesShot(17.05, "A2", (1.40,  -4.30),  1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(-0.55, -1.00)),
        DoublesShot(17.90, "B1", (-1.55,  2.70), -1.0, "defense_block", apex_boost=2.50, drag=0.50),
        DoublesShot(19.30, "A1", (-1.45, -4.25), -1.0, "clear",         apex_boost=0.64, drag=0.38),
        DoublesShot(20.35, "B2", (1.45,   2.80),  1.0, "lunge_right",   apex_boost=2.55, drag=0.50),
        # Climax: red jump smash -> blue far-right dive save at the net (~58 - 59s real)
        DoublesShot(21.75, "A2", (1.00,  -4.45),  1.0, "smash",         apex_boost=0.08, drag=0.20, partner_pos=(-0.55, -1.00)),
        DoublesShot(22.55, "B2", (1.95,   1.45),  1.0, "dive_save",     apex_boost=2.60, drag=0.52),
        DoublesShot(24.00, "A1", (-1.30, -4.30), -1.0, "clear",         apex_boost=2.55, drag=0.50),
        DoublesShot(25.40, "B1", (-1.45,  4.00), -1.0, "clear",         apex_boost=2.70, drag=0.52),
        # Red winning smash, far players dive in vain (~67s real)
        DoublesShot(
            t_contact=26.85, hitter="A2", hitter_pos=(0.80, -4.45), hitter_facing=1.0,
            shot_type="smash", apex_boost=0.08, drag=0.20, partner_pos=(-0.60, -1.05),
            t_floor_land=27.70, floor_pos=(-1.70, 2.60),
            loser_diver="B1", loser_miss_pos=(-1.10, 2.40), loser_miss_facing=-1.0,
        ),
    ]
    slow = [
        SlowMoWindow(21.55, 21.95, stretch_factor=1.9),
        SlowMoWindow(22.35, 22.80, stretch_factor=2.1),
        SlowMoWindow(26.65, 27.05, stretch_factor=2.0),
    ]
    ctrl = DoublesMatchControllerV5(rigs, shots, sim_duration=29.20, slow_windows=slow)
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(6.70,  (0.20,  0.45), 0.88),
            CameraKeyframe(8.80,  (0.0,   0.0),  0.98),
            CameraKeyframe(17.05, (0.15, -0.45), 0.87),
            CameraKeyframe(18.80, (0.0,   0.0),  0.96),
            CameraKeyframe(21.75, (0.18, -0.50), 0.84),   # red jump smash
            CameraKeyframe(22.55, (0.45,  0.75), 0.83),   # blue far-right dive save
            CameraKeyframe(24.60, (0.0,   0.05), 0.94),
            CameraKeyframe(26.85, (0.10, -0.45), 0.84),   # winning smash
            CameraKeyframe(27.80, (-0.35, 0.70), 0.85),   # floor IN
            CameraKeyframe(28.70, (0.0,   0.0),  1.00),
            CameraKeyframe(29.20, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=6.70,  duration=0.20, amplitude=0.09),
            CameraShake(t_start=21.75, duration=0.26, amplitude=0.12),
            CameraShake(t_start=26.85, duration=0.30, amplitude=0.13),
        ],
    )
    return ctrl, cam


class V5_Test6c_Hook(MovingCameraScene):
    """4.2s 2-beat Action Hook: Red Jump Smash -> Blue far-right Dive Save (Rally 2) (final winner not shown)."""
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, _ = build_rally2_controller()
        t_sim = ValueTracker(21.05)
        _add_arena_with_crowd(self, t_sim.get_value, excitement_times=EXCITEMENT_R2)
        self.camera.frame.set(width=HOOK_W).move_to(HOOK_C)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_arena_pill("NO WAY HE SAVED THAT!", bg_color=PALETTE.team_b_accent, y_pos=6.25)
        self.add(players, sh, hook_pill)

        # Beat 1 (0.0s - 1.65s): Red A2 leaps & smashes
        self.play(
            t_sim.animate.set_value(21.85),
            self.camera.frame.animate.set(width=9.0 * 0.84).move_to(np.array([0.28, -0.15, 0.0])),
            run_time=1.65,
            rate_func=rate_functions.ease_in_out_sine,
        )
        # Beat 2 (1.65s - 3.60s): track across the net to Blue B2's far-right Dive Save
        self.play(
            t_sim.animate.set_value(22.80),
            self.camera.frame.animate.set(width=9.0 * 0.81).move_to(np.array([0.46, 0.80, 0.0])),
            run_time=1.95,
            rate_func=rate_functions.ease_out_cubic,
        )
        # Beat 3 (3.60s - 4.20s): pull back to the full arena
        self.play(
            t_sim.animate.set_value(23.15),
            FadeOut(hook_pill),
            self.camera.frame.animate.set(width=9.0).move_to(ORIGIN),
            run_time=0.60,
            rate_func=linear,
        )


class V5_Test6c_Rally1(MovingCameraScene):
    """Rally 1 of input/test6.mp4 (0 - 25s real)."""
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, cam = build_rally1_controller()

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())
        _add_arena_with_crowd(self, t_sim_fn, excitement_times=EXCITEMENT_R1)

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set(width=width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(players, sh)

        pill_intro = make_arena_pill("RALLY 1", bg_color=PALETTE.ui_pill_dark, y_pos=6.45)
        pill_smash = make_arena_pill("DOUBLE SMASH!", bg_color=PALETTE.team_b_accent, y_pos=6.45)
        pill_save = make_arena_pill("WHAT A DIVE SAVE!", bg_color=PALETTE.team_a_accent, y_pos=6.45)
        pill_pt = make_arena_pill("POINT: TEAM RED!", bg_color=PALETTE.team_a_accent, y_pos=6.45)

        t_smash_real = ctrl.time_warp.sim_to_real(15.45)
        t_save_real = ctrl.time_warp.sim_to_real(18.70)
        t_pt_real = ctrl.time_warp.sim_to_real(22.45)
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


class V5_Test6c_Rally2(MovingCameraScene):
    """Rally 2 of input/test6.mp4 (37 - 68s real, 31s marathon)."""
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, cam = build_rally2_controller()

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())
        _add_arena_with_crowd(self, t_sim_fn, excitement_times=EXCITEMENT_R2)

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set(width=width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(players, sh)

        pill_intro = make_arena_pill("RALLY 2  •  31s MARATHON", bg_color=PALETTE.ui_pill_dark, y_pos=6.45)
        pill_smash = make_arena_pill("MONSTER SMASH!", bg_color=PALETTE.team_a_accent, y_pos=6.45)
        pill_save = make_arena_pill("STILL ALIVE!", bg_color=PALETTE.team_b_accent, y_pos=6.45)
        pill_pt = make_arena_pill("POINT: TEAM RED!", bg_color=PALETTE.team_a_accent, y_pos=6.45)

        t_smash_real = ctrl.time_warp.sim_to_real(21.55)
        t_save_real = ctrl.time_warp.sim_to_real(22.50)
        t_pt_real = ctrl.time_warp.sim_to_real(27.70)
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


class V5_Test6c_Ending(MovingCameraScene):
    """Winner payoff (TEAM RED WINS!) + both Blue players slumped + CTA + Seamless Loop to Frame 0."""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        rigs = make_v5_rigs()
        t = ValueTracker(0.0)
        _add_arena_with_crowd(self, t.get_value, excitement_times=(0.0, 0.9))

        tr_a1 = CausalTrack(rigs["A1"], [
            TrackPoint(0.0, (-0.75, -2.55), "standing",       1.0, "smooth"),
            TrackPoint(0.7, (-0.75, -2.55), "celebrate_rise", 1.0, "smooth"),
            TrackPoint(1.4, (-0.75, -2.55), "celebrate_peak", 1.0, "decel"),
            TrackPoint(3.4, (-0.75, -2.55), "celebrate_peak", 1.0, "smooth"),
        ])
        tr_a2 = CausalTrack(rigs["A2"], [
            TrackPoint(0.0, (0.75, -3.20), "standing",       1.0, "smooth"),
            TrackPoint(0.8, (0.75, -3.20), "celebrate_rise", 1.0, "smooth"),
            TrackPoint(1.5, (0.75, -3.20), "celebrate_peak", 1.0, "decel"),
            TrackPoint(3.4, (0.75, -3.20), "celebrate_peak", 1.0, "smooth"),
        ])
        tr_b1 = CausalTrack(rigs["B1"], [
            TrackPoint(0.0, (-1.10, 2.45), "standing",     -1.0, "smooth"),
            TrackPoint(1.0, (-1.10, 2.40), "defeat_slump", -1.0, "decel"),
            TrackPoint(3.4, (-1.10, 2.40), "defeat_slump", -1.0, "smooth"),
        ])
        tr_b2 = CausalTrack(rigs["B2"], [
            TrackPoint(0.0, (0.70, 2.95), "standing",     1.0, "smooth"),
            TrackPoint(1.2, (0.70, 2.90), "defeat_slump", 1.0, "decel"),
            TrackPoint(3.4, (0.70, 2.90), "defeat_slump", 1.0, "smooth"),
        ])

        p_grp = always_redraw(lambda: VGroup(
            tr_b2.build_at(t.get_value()),
            tr_b1.build_at(t.get_value()),
            tr_a1.build_at(t.get_value()),
            tr_a2.build_at(t.get_value()),
        ))
        shuttle_settled = build_shuttlecock_v5(np.array([-1.70, 2.60, 0.0]), np.array([0.4, 1.0, 0.0]), scale=1.32)
        self.add(p_grp, shuttle_settled)

        win_pill = make_arena_pill("TEAM RED WINS!", bg_color=p.team_a_accent, y_pos=7.38)
        cta_pill = make_arena_pill("COULD YOU SURVIVE THAT?", bg_color=p.ui_pill_dark, y_pos=6.64)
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
        # Seamless Loop: whip-zoom straight back to V5_Test6c_Hook Frame-0!
        self.play(
            t.animate.set_value(3.4),
            FadeOut(ui_group),
            self.camera.frame.animate.set(width=HOOK_W).move_to(HOOK_C),
            run_time=0.55,
            rate_func=rate_functions.ease_in_out_cubic,
        )


class V5_Test6c_Thumbnail(MovingCameraScene):
    """High-CTR V5 Cover for test6: Red Jump Smash vs. Blue far-right Dive Save!"""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        bg = build_stadium_background()
        crowd = build_reactive_crowd(21.85, excitement_times=EXCITEMENT_R2)
        floor_layer, net_layer = build_pro_court()
        self.add(bg, crowd, floor_layer, net_layer)

        rigs = {
            "A1": StickmanRigV5(scale=1.06, accent_color=p.team_a_accent, stroke_w=5.6),
            "A2": StickmanRigV5(scale=1.12, accent_color=p.team_a_accent, stroke_w=5.8),
            "B1": StickmanRigV5(scale=0.86, accent_color=p.team_b_accent, stroke_w=5.4),
            "B2": StickmanRigV5(scale=0.92, accent_color=p.team_b_accent, stroke_w=5.6),
        }

        pB1 = rigs["B1"].build_mobject(np.array([-1.35, 2.35, 0.0]), POSES_V5["defense_low"],  facing_x=-1.0)
        pB2 = rigs["B2"].build_mobject(np.array([1.10,  2.20, 0.0]), POSES_V5["dive_reach"],   facing_x=1.0)
        pA1 = rigs["A1"].build_mobject(np.array([-1.25,-1.55, 0.0]), POSES_V5["ready"],        facing_x=1.0)
        pA2 = rigs["A2"].build_mobject(np.array([0.78, -3.55, 0.0]), POSES_V5["smash_contact"],facing_x=1.0)

        contact_pt = pA2.racket_head_center
        dive_racket_pt = pB2.racket_head_center
        flight_vec = dive_racket_pt - contact_pt

        smash_glow = Circle(radius=1.40, fill_color=p.vfx_gold, fill_opacity=0.17, stroke_width=0).move_to(contact_pt)
        dive_glow = Circle(radius=1.15, fill_color=p.team_b_accent, fill_opacity=0.16, stroke_width=0).move_to(dive_racket_pt)

        slines = build_speed_lines(flight_vec, contact_pt + flight_vec * 0.45, opacity=0.72, color=p.vfx_gold, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.20, color=p.vfx_gold, max_radius=1.30, n_rays=14)
        pin_flash = Circle(radius=0.24, fill_color=WHITE, fill_opacity=0.96, stroke_width=0).move_to(contact_pt)

        sh_pos = contact_pt + flight_vec * 0.56
        trail = VGroup()
        n_seg = 10
        for i in range(n_seg):
            a = contact_pt + flight_vec * (0.56 * i / n_seg)
            b = contact_pt + flight_vec * (0.56 * (i + 1) / n_seg)
            frac = (i + 1) / n_seg
            trail.add(Line(a, b, color=p.vfx_gold, stroke_width=2.5 + 8.5 * frac, stroke_opacity=0.25 + 0.65 * frac))

        dive_streaks = VGroup(
            Line(np.array([-0.15, 2.35, 0.0]), np.array([0.45, 2.30, 0.0]), color=WHITE, stroke_width=3.0, stroke_opacity=0.45),
            Line(np.array([-0.10, 2.08, 0.0]), np.array([0.52, 2.05, 0.0]), color=p.team_b_accent, stroke_width=2.8, stroke_opacity=0.58),
        )
        target_ring = Circle(radius=0.46, color=p.vfx_gold, stroke_width=3.0, stroke_opacity=0.80).move_to(dive_racket_pt)
        shuttle = build_shuttlecock_v5(sh_pos, flight_vec, scale=1.92)

        scrim_layers = VGroup(
            Rectangle(width=10.0, height=2.95, fill_color="#031428", fill_opacity=0.90, stroke_width=0).move_to(np.array([0.0, 7.35, 0.0])),
            Rectangle(width=10.0, height=0.55, fill_color="#031428", fill_opacity=0.45, stroke_width=0).move_to(np.array([0.0, 5.62, 0.0])),
        )

        badge_bg = RoundedRectangle(
            corner_radius=0.14, width=5.35, height=0.52,
            fill_color=p.team_a_accent, fill_opacity=1.0, stroke_color=WHITE, stroke_width=1.6,
        ).move_to(np.array([0.0, 7.45, 0.0]))
        badge_sh = badge_bg.copy().set_fill("#020D1A", opacity=0.65).set_stroke(width=0).shift(DOWN * 0.07 + RIGHT * 0.06)
        badge_txt = Text("31s MARATHON RALLY!", font=p.mono_font, font_size=24, color=WHITE, weight=BOLD).move_to(badge_bg)

        def _shadow_text(txt: str, fsize: float, col: str, y: float) -> VGroup:
            fg = Text(txt, font=p.mono_font, font_size=fsize, color=col, weight=BOLD).move_to(np.array([0.0, y, 0.0]))
            sh = Text(txt, font=p.mono_font, font_size=fsize, color="#020D1A", weight=BOLD).move_to(np.array([0.07, y - 0.08, 0.0]))
            return VGroup(sh, fg)

        line1 = _shadow_text("JUMP SMASH vs", 54, WHITE, 6.66)
        line2 = _shadow_text("FLYING SAVE!", 52, p.vfx_gold, 5.95)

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
            pB1, pB2, dive_streaks, slines, trail, burst, pin_flash,
            pA1, pA2, target_ring, shuttle,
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


def _hook_audio_events() -> list[AudioEvent]:
    """Audio for the 4.2s Hook, timed by inverting the Hook's rate funcs:
    smash (sim 21.75) lands at ~1.27s of Beat 1 (ease_in_out_sine), dive save (sim 22.55) at ~2.35s (ease_out_cubic)."""
    return [
        AudioEvent(0.55, "PLAYER_JUMP", 0.25),
        AudioEvent(1.27, "SMASH", 0.25, shot_type="smash"),
        AudioEvent(2.35, "SHUTTLECOCK_CONTACT", 0.45, shot_type="dive_save"),
        AudioEvent(2.52, "CROWD_OOH", 0.0),
    ]


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    media = f"media/videos/{MODULE}/1920p30"

    # 1. Render thumbnail + Hook + full rally + Ending at 1080x1920 @ 30 FPS
    _run([manim_bin, "-s", "-r", "1080,1920", f"v5/{MODULE}.py", "V5_Test6c_Thumbnail"])
    thumbs = sorted(
        (os.path.join(dp, f) for dp, _, fs in os.walk(f"media/images/{MODULE}") for f in fs if f.startswith("V5_Test6c_Thumbnail") and f.endswith(".png")),
        key=os.path.getmtime,
    )
    shutil.copy(thumbs[-1], f"{OUT_DIR}/thumbnail_v5.png")

    scenes = ["V5_Test6c_Hook", "V5_Test6c_Rally1", "V5_Test6c_Rally2", "V5_Test6c_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", f"v5/{MODULE}.py", *scenes])

    concat_file = f"{OUT_DIR}/concat_v5.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../{media}/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_v5.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    hook_dur = _ffprobe_dur(f"{media}/V5_Test6c_Hook.mp4")
    r1_dur = _ffprobe_dur(f"{media}/V5_Test6c_Rally1.mp4")
    total_dur = _ffprobe_dur(silent_mp4)

    # 2. 4-layer Stylized Realistic Audio synced across Hook + Rally + Ending
    ctrl1, _ = build_rally1_controller()
    ctrl2, _ = build_rally2_controller()
    events = (
        _hook_audio_events()
        + ctrl1.extract_stylized_audio_events(scene_real_offset=hook_dur)
        + ctrl2.extract_stylized_audio_events(scene_real_offset=hook_dur + r1_dur)
    )

    wav = f"{OUT_DIR}/audio_final_v5.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, total_dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v5.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.80:attack=1:release=30:level=disabled",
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
    print(f"\n=== BUILT {out_mp4} (Hook={hook_dur:.2f}s, R1={r1_dur:.2f}s, Total={total_dur:.2f}s) ===\n{info}")


if __name__ == "__main__":
    build_all()

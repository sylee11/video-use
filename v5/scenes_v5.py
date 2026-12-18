"""
v5/scenes_v5.py — Stickman Badminton V5.0 Pro Arena Doubles Scenes (33s Short-Form).

Outputs neatly into output/v5/:
  - output/v5/preview_v5.mp4   (10.5s Hook + Rally + Smash + Dive Save in Pro Arena)
  - output/v5/final_v5.mp4     (1080x1920 @ 30 FPS, ~33s, H.264 + AAC Stereo <= -1.0 dBTP)
  - output/v5/thumbnail_v5.png (1080x1920 vertical Pro Arena cover)

Usage:
  ./.manim-env/bin/python -m v5.scenes_v5 preview
  ./.manim-env/bin/python -m v5.scenes_v5 final
  ./.manim-env/bin/python -m v5.scenes_v5 thumb
  ./.manim-env/bin/python -m v5.scenes_v5 all
"""

import os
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
from v4.story_engine import FORMATS
from v5.environment import (
    build_pro_court,
    build_reactive_crowd,
    build_stadium_background,
)
from v5.rig_v5 import DoublesMatchControllerV5, POSES_V5, StickmanRigV5, build_shuttlecock_v5
from v5.theme import PALETTE

config.frame_width = 9.0
config.frame_height = 16.0

OUT_DIR = "output/v5"
ACTIVE_FORMAT = FORMATS["impossible_saves"]


def make_v5_rigs() -> dict[str, StickmanRigV5]:
    """High-contrast white stickmen on BWF Sport Teal court: Team A = Red, Team B = Sky Blue."""
    p = PALETTE
    return {
        "A1": StickmanRigV5(scale=0.98, accent_color=p.team_a_accent, stroke_w=5.2),
        "A2": StickmanRigV5(scale=0.98, accent_color=p.team_a_accent, stroke_w=5.2),
        "B1": StickmanRigV5(scale=0.78, accent_color=p.team_b_accent, stroke_w=5.0),
        "B2": StickmanRigV5(scale=0.78, accent_color=p.team_b_accent, stroke_w=5.0),
    }


def make_arena_pill(text: str, bg_color: str, y_pos: float = 6.55) -> VGroup:
    p = PALETTE
    t = Text(text, font=p.mono_font, font_size=26, color=p.ui_text_light, weight=BOLD)
    bg = RoundedRectangle(
        corner_radius=0.14, width=min(8.0, t.width + 0.78), height=0.64,
        fill_color=bg_color, fill_opacity=0.95, stroke_color=WHITE, stroke_width=1.4,
    )
    return VGroup(bg, t).move_to(np.array([0.0, y_pos, 0.0]))


def build_v5_controller() -> tuple[DoublesMatchControllerV5, CameraController]:
    """Full-court 2.5D Doubles rally with distinct Drop / Drive / Clear / Smash elevation profiles."""
    rigs = make_v5_rigs()
    shots = [
        # Setup (Wide Shot: deep baseline clear -> tight net drop)
        DoublesShot(0.25,  "A1", (-0.65, -4.65),  1.0, "clear",         apex_boost=2.75, drag=0.52),
        DoublesShot(1.65,  "B2", (1.60,   3.95), -1.0, "clear",         apex_boost=0.55, drag=0.45),
        DoublesShot(2.85,  "A2", (0.75,  -0.95),  1.0, "lunge_right",   apex_boost=0.48, drag=0.42),

        # Build-up (Medium Shot: fast drives + deep baseline clears)
        DoublesShot(4.05,  "B1", (-1.55,  1.25), -1.0, "lunge_left",    apex_boost=0.68, drag=0.38),
        DoublesShot(5.25,  "A1", (-2.05, -3.20),  1.0, "lunge_left",    apex_boost=0.62, drag=0.36),
        DoublesShot(6.40,  "B2", (1.50,   1.45),  1.0, "lunge_right",   apex_boost=0.52, drag=0.42),
        DoublesShot(7.60,  "A2", (1.85,  -1.15),  1.0, "lunge_right",   apex_boost=2.65, drag=0.52),
        DoublesShot(9.05,  "B1", (-1.45,  4.10), -1.0, "clear",         apex_boost=2.70, drag=0.52),
        DoublesShot(10.60, "A1", (-0.85, -4.75),  1.0, "clear",         apex_boost=2.60, drag=0.52),
        DoublesShot(12.05, "B2", (1.45,   4.15), -1.0, "clear",         apex_boost=2.85, drag=0.50),

        # Climax 1: Team A (Red) deep Jump Smash!
        DoublesShot(13.85, "A2", (0.55,  -4.65),  1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(-0.55, -0.95)),
        DoublesShot(14.65, "B2", (1.65,   2.85),  1.0, "defense_block", apex_boost=0.65, drag=0.44),
        DoublesShot(15.85, "A1", (-0.65, -0.85),  1.0, "lunge_left",    apex_boost=0.46, drag=0.40),

        # Climax 2: Team B (Sky Blue) Impossible 7-phase Dive Save!
        DoublesShot(17.65, "B1", (-1.75,  1.20), -1.0, "dive_save",     apex_boost=2.55, drag=0.50),

        # Climax 3 & Payoff: Team B Comeback Winning Smash -> Team A Dive Miss -> Corner IN!
        DoublesShot(19.45, "A2", (1.80,  -3.85),  1.0, "lunge_right",   apex_boost=2.65, drag=0.50),
        DoublesShot(
            t_contact=21.65,
            hitter="B2",
            hitter_pos=(0.55, 4.10),
            hitter_facing=-1.0,
            shot_type="smash",
            apex_boost=0.08,
            drag=0.20,
            partner_pos=(-0.55, 1.15),
            t_floor_land=22.65,
            floor_pos=(-2.45, -4.45),
            loser_diver="A1",
            loser_miss_pos=(-1.55, -4.15),
            loser_miss_facing=-1.0,
        ),
    ]

    slow = [
        SlowMoWindow(13.65, 14.05, stretch_factor=2.0),
        SlowMoWindow(17.40, 17.95, stretch_factor=2.2),
        SlowMoWindow(21.45, 21.85, stretch_factor=2.0),
    ]
    ctrl = DoublesMatchControllerV5(rigs, shots, sim_duration=25.34, slow_windows=slow)

    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),  # Wide Shot
            CameraKeyframe(3.20,  (0.0,   0.0),  1.00),
            CameraKeyframe(6.40,  (0.05, -0.05), 0.93),  # Medium Shot
            CameraKeyframe(12.00, (0.0,   0.0),  0.96),
            CameraKeyframe(13.85, (0.10, -0.45), 0.84),  # Action Close-up: Smash
            CameraKeyframe(15.20, (0.0,   0.15), 0.93),
            CameraKeyframe(17.65, (-0.42, 0.80), 0.83),  # Action Close-up: Dive Save
            CameraKeyframe(19.60, (0.0,   0.15), 0.94),
            CameraKeyframe(21.65, (0.15,  0.60), 0.84),  # Action Close-up: Winning Smash
            CameraKeyframe(22.80, (-0.38,-0.75), 0.85),  # Payoff: Floor IN
            CameraKeyframe(24.40, (0.0,   0.0),  1.00),
            CameraKeyframe(25.34, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=13.85, duration=0.24, amplitude=0.11),
            CameraShake(t_start=21.65, duration=0.30, amplitude=0.13),
        ],
    )
    return ctrl, cam


def _add_arena_with_crowd(
    scene,
    t_sim_fn,
    excitement_times: tuple[float, ...] = (13.85, 17.65, 21.65, 22.65),
):
    """Layered arena: tiered stands -> reactive crowd silhouettes -> emerald court & net."""
    bg = build_stadium_background()
    crowd = always_redraw(lambda: build_reactive_crowd(t_sim_fn(), excitement_times=excitement_times))
    floor_layer, net_layer = build_pro_court()
    scene.add(bg, crowd, floor_layer, net_layer)


# ─────────────────────────────────────────────────────────────────────────────
# V5 SCENES
# ─────────────────────────────────────────────────────────────────────────────
class V5_Hook(MovingCameraScene):
    """Frame-0 Action Hook inside the Pro BWF Arena (0.0s - 2.2s, zero blank frames)."""
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, _ = build_v5_controller()
        t_sim = ValueTracker(16.55)
        _add_arena_with_crowd(self, t_sim.get_value)
        self.camera.frame.set(width=9.0 * 0.84).move_to(np.array([-0.40, 0.78, 0.0]))

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_arena_pill(ACTIVE_FORMAT.hook_text, bg_color=PALETTE.team_a_accent, y_pos=6.15)
        self.add(players, sh, hook_pill)

        self.play(
            t_sim.animate.set_value(17.75),
            self.camera.frame.animate.set(width=9.0 * 0.81).move_to(np.array([-0.45, 0.85, 0.0])),
            run_time=1.80,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.play(
            t_sim.animate.set_value(18.05),
            FadeOut(hook_pill),
            self.camera.frame.animate.set(width=9.0).move_to(ORIGIN),
            run_time=0.40,
            rate_func=linear,
        )


class V5_MainStory(MovingCameraScene):
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, cam = build_v5_controller()

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())
        _add_arena_with_crowd(self, t_sim_fn)

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set(width=width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(players, sh)

        pill_smash = make_arena_pill(ACTIVE_FORMAT.smash_text, bg_color=PALETTE.team_a_accent, y_pos=6.45)
        pill_save = make_arena_pill(ACTIVE_FORMAT.save_text, bg_color=PALETTE.team_b_accent, y_pos=6.45)

        total_real = ctrl.time_warp.real_duration
        self.play(t_real.animate.set_value(13.50), run_time=13.50, rate_func=linear)
        self.play(t_real.animate.set_value(13.85), FadeIn(pill_smash, scale=0.88), run_time=0.35, rate_func=linear)
        self.play(t_real.animate.set_value(14.85), run_time=1.00, rate_func=linear)
        self.play(t_real.animate.set_value(15.20), FadeOut(pill_smash), run_time=0.35, rate_func=linear)

        self.play(t_real.animate.set_value(17.60), run_time=2.40, rate_func=linear)
        self.play(t_real.animate.set_value(17.95), FadeIn(pill_save, scale=0.88), run_time=0.35, rate_func=linear)
        self.play(t_real.animate.set_value(19.00), run_time=1.05, rate_func=linear)
        self.play(t_real.animate.set_value(19.35), FadeOut(pill_save), run_time=0.35, rate_func=linear)

        self.play(t_real.animate.set_value(total_real), run_time=total_real - 19.35, rate_func=linear)


class V5_Ending(MovingCameraScene):
    """Winner payoff (TEAM BLUE WINS!) + Loser slump + CTA + seamless loop whip-zoom to Frame 0."""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        rigs = make_v5_rigs()
        t = ValueTracker(0.0)
        _add_arena_with_crowd(self, t.get_value, excitement_times=(0.0, 0.9))

        tr_b1 = CausalTrack(rigs["B1"], [
            TrackPoint(0.0, (-0.80, 1.80), "standing",       -1.0, "smooth"),
            TrackPoint(0.7, (-0.80, 1.80), "celebrate_rise", -1.0, "smooth"),
            TrackPoint(1.4, (-0.80, 1.80), "celebrate_peak", -1.0, "decel"),
            TrackPoint(3.4, (-0.80, 1.80), "celebrate_peak", -1.0, "smooth"),
        ])
        tr_b2 = CausalTrack(rigs["B2"], [
            TrackPoint(0.0, (0.35, 2.55), "standing",       -1.0, "smooth"),
            TrackPoint(0.8, (0.35, 2.55), "celebrate_rise", -1.0, "smooth"),
            TrackPoint(1.5, (0.35, 2.55), "celebrate_peak", -1.0, "decel"),
            TrackPoint(3.4, (0.35, 2.55), "celebrate_peak", -1.0, "smooth"),
        ])
        # Authentic loser reaction: A1 slumps hands-on-knees in defeat!
        tr_a1 = CausalTrack(rigs["A1"], [
            TrackPoint(0.0, (-1.35, -4.15), "standing",     -1.0, "smooth"),
            TrackPoint(1.1, (-1.25, -4.05), "defeat_slump", -1.0, "decel"),
            TrackPoint(3.4, (-1.25, -4.05), "defeat_slump", -1.0, "smooth"),
        ])
        tr_a2 = CausalTrack(rigs["A2"], [
            TrackPoint(0.0, (1.45, -3.35), "standing", 1.0, "smooth"),
            TrackPoint(3.4, (1.35, -3.35), "standing", 1.0, "smooth"),
        ])

        p_grp = always_redraw(lambda: VGroup(
            tr_b2.build_at(t.get_value()),
            tr_b1.build_at(t.get_value()),
            tr_a1.build_at(t.get_value()),
            tr_a2.build_at(t.get_value()),
        ))
        shuttle_settled = build_shuttlecock_v5(np.array([-2.85, -4.45, 0.0]), np.array([-0.2, -1.0, 0.0]), scale=1.32)
        self.add(p_grp, shuttle_settled)

        # Clear winning payoff badge + CTA attached cleanly to payoff (P5, clear of back A-board)
        win_pill = make_arena_pill("TEAM BLUE WINS!", bg_color=p.team_b_accent, y_pos=7.38)
        cta_pill = make_arena_pill(ACTIVE_FORMAT.cta_text, bg_color=p.ui_pill_dark, y_pos=6.64)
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
        # Seamless Loopability (P5): whip-zoom straight into V5_Hook's Frame-0 framing (no dead blank fade!)
        self.play(
            t.animate.set_value(3.4),
            FadeOut(ui_group),
            self.camera.frame.animate.set(width=9.0 * 0.84).move_to(np.array([-0.40, 0.78, 0.0])),
            run_time=0.55,
            rate_func=rate_functions.ease_in_out_cubic,
        )


class V5_Preview(MovingCameraScene):
    def construct(self):
        self.camera.background_color = PALETTE.arena_wall
        ctrl, cam = build_v5_controller()
        t_sim = ValueTracker(16.55)
        _add_arena_with_crowd(self, t_sim.get_value)

        self.camera.frame.set(width=9.0 * 0.84).move_to(np.array([-0.40, 0.78, 0.0]))
        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_arena_pill(ACTIVE_FORMAT.hook_text, bg_color=PALETTE.team_a_accent, y_pos=6.15)
        self.add(players, sh, hook_pill)

        self.play(t_sim.animate.set_value(17.75), run_time=1.65, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeOut(hook_pill), self.camera.frame.animate.set(width=9.0).move_to(ORIGIN), run_time=0.35)

        t_sim.set_value(11.0)
        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim.get_value())
            frame.set(width=width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)
        self.play(t_sim.animate.set_value(19.0), run_time=8.5, rate_func=linear)


class V5_CourtPreview(Scene):
    """Full-court 1080x1920 preview for inspecting Courtside & Stadium Advertising."""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        bg = build_stadium_background()
        crowd = build_reactive_crowd(0.0)
        floor_layer, net_layer = build_pro_court()
        rigs = make_v5_rigs()
        pB2 = rigs["B2"].build_mobject(np.array([1.25,  3.25, 0.0]), POSES_V5["ready"], facing_x=-1.0)
        pB1 = rigs["B1"].build_mobject(np.array([-1.15, 1.85, 0.0]), POSES_V5["ready"], facing_x=-1.0)
        pA1 = rigs["A1"].build_mobject(np.array([-1.35,-3.40, 0.0]), POSES_V5["ready"], facing_x=1.0)
        pA2 = rigs["A2"].build_mobject(np.array([1.35, -3.40, 0.0]), POSES_V5["ready"], facing_x=1.0)
        self.add(bg, crowd, floor_layer, net_layer, pB2, pB1, pA1, pA2)


class V5_Thumbnail(MovingCameraScene):
    """High-CTR 9:16 Vertical Cover: Tight Action Framing + Layered Scrim + 3D Typography."""
    def construct(self):
        p = PALETTE
        self.camera.background_color = p.arena_wall
        bg = build_stadium_background()
        crowd = build_reactive_crowd(21.75)
        floor_layer, net_layer = build_pro_court()
        self.add(bg, crowd, floor_layer, net_layer)

        # Slightly larger hero rigs so players & rackets read unmistakably on mobile feeds
        rigs = {
            "A1": StickmanRigV5(scale=1.10, accent_color=p.team_a_accent, stroke_w=5.8),
            "A2": StickmanRigV5(scale=1.06, accent_color=p.team_a_accent, stroke_w=5.6),
            "B1": StickmanRigV5(scale=0.86, accent_color=p.team_b_accent, stroke_w=5.4),
            "B2": StickmanRigV5(scale=0.92, accent_color=p.team_b_accent, stroke_w=5.6),
        }

        pB2 = rigs["B2"].build_mobject(np.array([0.62,  2.15, 0.0]), POSES_V5["smash_contact"], facing_x=-1.0)
        pB1 = rigs["B1"].build_mobject(np.array([-1.32, 1.38, 0.0]), POSES_V5["ready"],         facing_x=-1.0)
        pA1 = rigs["A1"].build_mobject(np.array([-0.82,-2.72, 0.0]), POSES_V5["dive_reach"],    facing_x=-1.0)
        pA2 = rigs["A2"].build_mobject(np.array([1.68, -3.30, 0.0]), POSES_V5["defense_low"],   facing_x=1.0)

        contact_pt = pB2.racket_head_center
        dive_racket_pt = pA1.racket_head_center
        flight_vec = dive_racket_pt - contact_pt

        # 1. Dramatic spotlight focus glow behind the smash-to-dive diagonal
        smash_glow = Circle(radius=1.35, fill_color=p.vfx_gold, fill_opacity=0.16, stroke_width=0).move_to(contact_pt)
        dive_glow = Circle(radius=1.15, fill_color=p.team_a_accent, fill_opacity=0.14, stroke_width=0).move_to(dive_racket_pt)

        # 2. Blazing tapered smash comet trail + crisp speed lines + pinpoint contact flash
        slines = build_speed_lines(flight_vec, contact_pt + flight_vec * 0.45, opacity=0.72, color=p.vfx_gold, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.20, color=p.vfx_gold, max_radius=1.28, n_rays=14)
        pin_flash = Circle(radius=0.24, fill_color=WHITE, fill_opacity=0.96, stroke_width=0).move_to(contact_pt)

        sh_pos = contact_pt + flight_vec * 0.50
        trail = VGroup()
        n_seg = 10
        for i in range(n_seg):
            a = contact_pt + flight_vec * (0.50 * i / n_seg)
            b = contact_pt + flight_vec * (0.50 * (i + 1) / n_seg)
            frac = (i + 1) / n_seg
            trail.add(Line(a, b, color=p.vfx_gold, stroke_width=2.5 + 8.5 * frac, stroke_opacity=0.25 + 0.65 * frac))

        # Subtle dive-lunge motion streaks behind A1 to sell explosive horizontal speed
        dive_streaks = VGroup(
            Line(np.array([0.45, -2.55, 0.0]), np.array([1.25, -2.48, 0.0]), color=WHITE, stroke_width=3.2, stroke_opacity=0.45),
            Line(np.array([0.35, -2.85, 0.0]), np.array([1.10, -2.80, 0.0]), color=p.team_a_accent, stroke_width=2.8, stroke_opacity=0.55),
            Line(np.array([0.55, -3.10, 0.0]), np.array([1.22, -3.08, 0.0]), color=WHITE, stroke_width=2.2, stroke_opacity=0.35),
        )

        # Focus tension ring right around A1's outstretched racket
        target_ring = Circle(radius=0.46, color=p.vfx_gold, stroke_width=3.0, stroke_opacity=0.78).move_to(dive_racket_pt)
        shuttle = build_shuttlecock_v5(sh_pos, flight_vec, scale=1.92)

        # 3. Clean Studio Top Scrim behind headline (ends cleanly above the far baseline LED boards)
        scrim_layers = VGroup(
            Rectangle(width=10.0, height=2.95, fill_color="#031428", fill_opacity=0.90, stroke_width=0).move_to(np.array([0.0, 7.35, 0.0])),
            Rectangle(width=10.0, height=0.55, fill_color="#031428", fill_opacity=0.45, stroke_width=0).move_to(np.array([0.0, 5.62, 0.0])),
        )

        # 4. Punchy 3D Drop-Shadowed Headline Block (Top Safe Zone — zero overlap with players/VFX)
        badge_bg = RoundedRectangle(
            corner_radius=0.14, width=5.15, height=0.52,
            fill_color=p.team_a_accent, fill_opacity=1.0, stroke_color=WHITE, stroke_width=1.6,
        ).move_to(np.array([0.0, 7.45, 0.0]))
        badge_sh = badge_bg.copy().set_fill("#020D1A", opacity=0.65).set_stroke(width=0).shift(DOWN * 0.07 + RIGHT * 0.06)
        badge_txt = Text("2v2 IMPOSSIBLE SAVE!", font=p.mono_font, font_size=24, color=WHITE, weight=BOLD).move_to(badge_bg)

        def _shadow_text(txt: str, fsize: float, col: str, y: float) -> VGroup:
            fg = Text(txt, font=p.mono_font, font_size=fsize, color=col, weight=BOLD).move_to(np.array([0.0, y, 0.0]))
            sh = Text(txt, font=p.mono_font, font_size=fsize, color="#020D1A", weight=BOLD).move_to(np.array([0.07, y - 0.08, 0.0]))
            return VGroup(sh, fg)

        line1 = _shadow_text("NO WAY HE", 58, WHITE, 6.66)
        line2 = _shadow_text("SAVED THAT!", 52, p.vfx_gold, 5.95)

        # 5. Clean Bottom Brand & Hook Bar (Safely above near baseline & phone bottom UI)
        foot_txt = Text("STICKMAN BADMINTON  •  WHO WINS?", font=p.mono_font, font_size=20, color=WHITE, weight=BOLD)
        foot_bg = RoundedRectangle(
            corner_radius=0.14, width=foot_txt.width + 0.72, height=0.52,
            fill_color="#04172D", fill_opacity=0.92, stroke_color=p.vfx_gold, stroke_width=1.5,
        ).move_to(np.array([0.0, -5.68, 0.0]))
        foot_txt.move_to(foot_bg)

        # Balanced cinematic framing (all 4 sideline ad rails + hero enlarged players cleanly framed)
        self.camera.frame.set(width=9.0 * 0.97).move_to(np.array([0.0, 0.15, 0.0]))

        self.add(
            scrim_layers,
            smash_glow, dive_glow,
            pB2, pB1, dive_streaks, slines, trail, burst, pin_flash,
            pA1, pA2, target_ring, shuttle,
            badge_sh, badge_bg, badge_txt, line1, line2,
            foot_bg, foot_txt,
        )


# ─────────────────────────────────────────────────────────────────────────────
# BUILD CLI
# ─────────────────────────────────────────────────────────────────────────────
def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def _hook_audio_events() -> list[AudioEvent]:
    return [
        AudioEvent(0.25, "PLAYER_JUMP", -0.35),
        AudioEvent(1.55, "SHUTTLECOCK_CONTACT", -0.35, shot_type="dive_save"),
        AudioEvent(1.70, "CROWD_OOH", 0.0),
    ]


def build_preview():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "540,960", "--fps", "30", "v5/scenes_v5.py", "V5_Preview"])
    silent_mp4 = "media/videos/scenes_v5/960p30/V5_Preview.mp4"

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    ctrl, _ = build_v5_controller()
    events = _hook_audio_events()
    for s in ctrl.shots:
        if 11.0 <= s.t_contact <= 19.0:
            t_r = 2.0 + (s.t_contact - 11.0) * (8.5 / 8.0)
            pan = max(-0.55, min(0.55, s.hitter_pos[0] / 3.5))
            if s.shot_type == "smash":
                events.append(AudioEvent(t_r, "SMASH", pan, shot_type="smash"))
            elif s.shot_type == "dive_save":
                events.append(AudioEvent(t_r, "SHUTTLECOCK_CONTACT", pan, shot_type="dive_save"))
                events.append(AudioEvent(t_r + 0.16, "CROWD_OOH", 0.0))
            else:
                events.append(AudioEvent(t_r, "SHUTTLECOCK_CONTACT", pan, shot_type="drive"))

    wav = f"{OUT_DIR}/audio_preview_v5.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/preview_v5.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    fps_sample = 16.0 / max(1.0, dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=270:480,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.75,tile=4x4",
        "-frames:v", "1", f"{OUT_DIR}/preview_v5_review.jpg", "-loglevel", "error",
    ])
    print(f"=== BUILT {out_mp4} ({dur:.2f}s) ===")


def build_final():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    scenes = ["V5_Hook", "V5_MainStory", "V5_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", "v5/scenes_v5.py", *scenes])

    concat_file = f"{OUT_DIR}/concat_v5.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../media/videos/scenes_v5/1920p30/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_v5.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    hook_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", "media/videos/scenes_v5/1920p30/V5_Hook.mp4"],
        text=True,
    ).strip())
    total_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())

    ctrl, _ = build_v5_controller()
    events = _hook_audio_events() + ctrl.extract_stylized_audio_events(scene_real_offset=hook_dur)

    wav = f"{OUT_DIR}/audio_final_v5.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, total_dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v5.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    os.remove(silent_mp4)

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
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


def build_thumb():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "1080,1920", "--format=png", "-s", "v5/scenes_v5.py", "V5_Thumbnail"])
    _run(["cp", "media/images/scenes_v5/V5_Thumbnail_ManimCE_v0.22.1.png", f"{OUT_DIR}/thumbnail_v5.png"])
    print(f"=== BUILT {OUT_DIR}/thumbnail_v5.png ===")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "preview":
        build_preview()
    elif mode == "final":
        build_final()
    elif mode == "thumb":
        build_thumb()
    elif mode == "all":
        build_preview()
        build_final()
        build_thumb()
    else:
        raise ValueError(f"Unknown mode: {mode}")

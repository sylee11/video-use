"""
v3/match_test33.py — Stickman Badminton V3.0 DOUBLES (2v2) for input/test33.mp4.

Match: Men's Doubles — Team A (Near, Indonesia, Black) vs Team B (Far, China, Red Accent).
Outputs cleanly inside output/test33/:
  - output/test33/preview_v3.mp4    (11.0s doubles rotation + smash + dive preview)
  - output/test33/final_v3_full.mp4 (1080x1920 @ 30fps + 4-layer Stylized Realistic Audio)
  - output/test33/thumbnail_v3.png  (1080x1920 vertical 2v2 cover)

Usage:
  ./.manim-env/bin/python -m v3.match_test33 preview
  ./.manim-env/bin/python -m v3.match_test33 final
  ./.manim-env/bin/python -m v3.match_test33 thumb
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
from v3 import ACCENT_RED, BG_COLOR, INK_BLACK, MONO_FONT, SUBTLE_GRAY
from v3.audio_engine import StylizedBadmintonAudio
from v3.doubles_controller import DoublesMatchController, DoublesShot
from v3.match_controller import CausalTrack, SlowMoWindow, TrackPoint
from v3.objects import build_court, build_impact_burst, build_shuttlecock_v3, build_speed_lines
from v3.rig import POSES_V3, StickmanRigV3

config.frame_width = 9.0
config.frame_height = 16.0

OUT_DIR = "output/test33"
TEAM_A2_ACCENT = "#475569"  # Subtle slate headband to distinguish partner A2 on Black team


def make_doubles_rigs() -> dict[str, StickmanRigV3]:
    """Slightly trimmer scale (0.96 near, 0.77 far) so 4 players breathe cleanly on 9:16."""
    return {
        "A1": StickmanRigV3(scale=0.96, accent_color=None, stroke_w=5.1),
        "A2": StickmanRigV3(scale=0.96, accent_color=TEAM_A2_ACCENT, stroke_w=5.1),
        "B1": StickmanRigV3(scale=0.77, accent_color=ACCENT_RED, stroke_w=4.9),
        "B2": StickmanRigV3(scale=0.77, accent_color=ACCENT_RED, stroke_w=4.9),
    }


def _make_tag(text: str, color: str) -> Text:
    t = Text(text, font=MONO_FONT, font_size=28, color=color, weight=BOLD)
    t.move_to(np.array([0.0, 6.45, 0.0]))
    return t


def build_test33_preview_controller() -> tuple[DoublesMatchController, CameraController]:
    """11.0s focused 2v2 preview: Flat-drive exchange -> A1 Jump Smash -> B1 Dive Save -> B2 Counter Smash."""
    rigs = make_doubles_rigs()
    shots = [
        DoublesShot(0.30, "A2", (0.25, -1.6),  1.0, "lunge_right",   apex_boost=1.05, drag=0.45),
        DoublesShot(1.45, "B1", (-0.9,  2.2), -1.0, "lunge_left",    apex_boost=1.30, drag=0.48),
        DoublesShot(2.65, "A1", (-0.5, -3.3),  1.0, "clear",         apex_boost=1.65, drag=0.48),
        DoublesShot(4.10, "B2", (1.1,   2.6), -1.0, "clear",         apex_boost=1.80, drag=0.46),
        # A1 Jump Smash (Front-Back attack: A2 guards net; B1 & B2 defend side-by-side!)
        DoublesShot(5.75, "A1", (-0.3, -3.5),  1.0, "smash",         apex_boost=0.35, drag=0.24),
        DoublesShot(6.55, "B2", (1.25,  2.5),  1.0, "defense_block", apex_boost=1.20, drag=0.48),
        DoublesShot(7.65, "A2", (0.85, -1.7),  1.0, "lunge_right",   apex_boost=0.95, drag=0.44),
        # B1 7-phase Dive Save to far-left!
        DoublesShot(9.35, "B1", (-1.35, 1.75),-1.0, "dive_save",     apex_boost=1.85, drag=0.48),
    ]
    slow = [
        SlowMoWindow(5.55, 5.95, stretch_factor=2.0),
        SlowMoWindow(9.15, 9.55, stretch_factor=2.0),
    ]
    ctrl = DoublesMatchController(rigs, shots, sim_duration=10.2, slow_windows=slow)
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00, (0.0,   0.0),  1.00),
            CameraKeyframe(5.75, (-0.10,-0.45), 0.86),
            CameraKeyframe(7.20, (0.15,  0.20), 0.94),
            CameraKeyframe(9.35, (-0.45, 0.85), 0.84),
            CameraKeyframe(10.2, (0.0,   0.0),  0.96),
        ],
        shakes=[CameraShake(t_start=5.75, duration=0.26, amplitude=0.12)],
    )
    return ctrl, cam


def build_test33_full_controller() -> tuple[DoublesMatchController, CameraController]:
    """
    FULL MEN'S DOUBLES RALLY recreating 0.0s - 37.5s of input/test33.mp4 (27 rapid doubles shots):
      - Part 1 (0.0s  - 11.0s): Team A Front-Back attack -> Team B counter-drive
      - Part 2 (11.0s - 20.5s): Rapid flat-drive battle + A2 Jump Smash (t=15.6s) + B1 dive block
      - Part 3 (20.5s - 31.0s): Heavy Smash Wave by Team A (A1 at 22.8s, A2 at 28.4s), Team B wall defense
      - Part 4 (31.0s - 38.5s): CLIMAX — Team B switches to Front-Back, B2 Winning Jump Smash (t=35.4s)
                                -> A1 dives flat & misses -> Shuttle slams IN -> Team B (Red) wins!
    """
    rigs = make_doubles_rigs()
    shots = [
        # ── PART 1: OPENING FRONT-BACK vs SIDE-BY-SIDE (0.0s - 11.0s) ──────
        DoublesShot(0.30,  "A1", (-0.3, -3.5),  1.0, "clear",         apex_boost=1.65, drag=0.48),
        DoublesShot(1.70,  "B2", (1.05,  2.5), -1.0, "defense_block", apex_boost=1.20, drag=0.48),
        DoublesShot(2.90,  "A2", (0.35, -1.6),  1.0, "lunge_right",   apex_boost=1.10, drag=0.46),
        DoublesShot(4.20,  "B1", (-1.15, 2.3), -1.0, "lunge_left",    apex_boost=1.55, drag=0.50),
        DoublesShot(5.65,  "A1", (0.20, -3.5),  1.0, "smash",         apex_boost=0.35, drag=0.25),
        DoublesShot(6.45,  "B1", (-1.20, 2.5), -1.0, "defense_block", apex_boost=1.40, drag=0.48),
        DoublesShot(7.80,  "A2", (-0.80,-2.1),  1.0, "lunge_left",    apex_boost=1.15, drag=0.46),
        DoublesShot(9.10,  "B2", (0.95,  1.8),  1.0, "lunge_right",   apex_boost=1.35, drag=0.48),
        DoublesShot(10.45, "A1", (-1.25,-2.9),  1.0, "lunge_left",    apex_boost=1.25, drag=0.46),

        # ── PART 2: RAPID FLAT-DRIVE BATTLE & A2 JUMP SMASH (11.0s - 20.5s) ─
        DoublesShot(11.65, "B1", (-0.95, 2.1), -1.0, "lunge_left",    apex_boost=0.95, drag=0.44),
        DoublesShot(12.80, "A2", (1.05, -2.0),  1.0, "lunge_right",   apex_boost=0.90, drag=0.44),
        DoublesShot(13.95, "B2", (1.10,  2.4), -1.0, "clear",         apex_boost=1.75, drag=0.46),
        DoublesShot(15.65, "A2", (0.35, -3.4),  1.0, "smash",         apex_boost=0.34, drag=0.24),
        DoublesShot(16.45, "B2", (1.20,  2.5),  1.0, "defense_block", apex_boost=1.25, drag=0.48),
        DoublesShot(17.70, "A1", (-0.50,-1.6),  1.0, "lunge_left",    apex_boost=1.00, drag=0.45),
        # B1 7-phase Dive Save to far-left at t=19.45!
        DoublesShot(19.45, "B1", (-1.35, 1.75),-1.0, "dive_save",     apex_boost=1.95, drag=0.48),

        # ── PART 3: TEAM A SMASH WAVE & TEAM B COUNTER (20.5s - 31.0s) ──────
        DoublesShot(21.15, "A2", (0.85, -2.6),  1.0, "lunge_right",   apex_boost=1.55, drag=0.50),
        DoublesShot(22.60, "B2", (0.80,  2.6), -1.0, "clear",         apex_boost=1.80, drag=0.46),
        DoublesShot(24.30, "A1", (-0.25,-3.5),  1.0, "smash",         apex_boost=0.34, drag=0.24),
        DoublesShot(25.10, "B1", (-1.15, 2.5), -1.0, "defense_block", apex_boost=1.45, drag=0.48),
        DoublesShot(26.55, "A2", (1.20, -2.5),  1.0, "lunge_right",   apex_boost=1.30, drag=0.48),
        DoublesShot(27.95, "B2", (0.45,  1.7), -1.0, "lunge_right",   apex_boost=1.10, drag=0.46),
        DoublesShot(29.30, "A1", (-1.20,-2.8),  1.0, "lunge_left",    apex_boost=1.65, drag=0.48),
        DoublesShot(30.80, "B1", (-0.75, 2.5), -1.0, "clear",         apex_boost=1.75, drag=0.48),

        # ── PART 4: CLIMAX — TEAM B FRONT-BACK & WINNING JUMP SMASH ─────────
        DoublesShot(32.30, "A2", (1.10, -2.9),  1.0, "lunge_right",   apex_boost=1.85, drag=0.48),
        DoublesShot(
            t_contact=34.50,
            hitter="B2",
            hitter_pos=(0.30, 2.85),
            hitter_facing=-1.0,
            shot_type="smash",
            apex_boost=0.30,
            drag=0.22,
            partner_pos=(-0.35, 1.45),
            t_floor_land=35.50,
            floor_pos=(-1.85, -2.95),
            loser_diver="A1",
            loser_miss_pos=(-1.10, -2.85),
            loser_miss_facing=-1.0,
        ),
    ]

    slow = [
        SlowMoWindow(15.45, 15.85, stretch_factor=2.0),   # +0.40s on A2 Jump Smash
        SlowMoWindow(19.20, 19.75, stretch_factor=2.2),   # +0.66s on B1 Dive Save
        SlowMoWindow(34.25, 34.75, stretch_factor=2.2),   # +0.60s on B2 Winning Jump Smash
    ]
    # sim_duration = 38.60s + 1.66s slow-mo = 40.26s real (+ 2.0s Opening + 6.0s Ending = ~48.3s!)
    ctrl = DoublesMatchController(rigs, shots, sim_duration=38.60, slow_windows=slow)

    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(5.65,  (0.05, -0.40), 0.88),
            CameraKeyframe(11.65, (0.0,   0.05), 0.96),
            CameraKeyframe(15.65, (0.10, -0.45), 0.85),
            CameraKeyframe(19.45, (-0.45, 0.85), 0.84),
            CameraKeyframe(22.60, (0.0,   0.0),  0.98),
            CameraKeyframe(24.30, (-0.10,-0.45), 0.86),
            CameraKeyframe(29.30, (0.0,   0.0),  0.98),
            CameraKeyframe(34.50, (0.15,  0.60), 0.84),  # B2 Winning Jump Smash
            CameraKeyframe(35.65, (-0.40,-0.75), 0.85),  # A1 Dive Miss + Floor IN!
            CameraKeyframe(37.40, (0.0,   0.0),  1.00),
            CameraKeyframe(38.60, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=5.65,  duration=0.24, amplitude=0.11),
            CameraShake(t_start=15.65, duration=0.26, amplitude=0.12),
            CameraShake(t_start=24.30, duration=0.26, amplitude=0.12),
            CameraShake(t_start=34.50, duration=0.34, amplitude=0.14),
        ],
    )
    return ctrl, cam


# ─────────────────────────────────────────────────────────────────────────────
# SCENES FOR input/test33.mp4 (DOUBLES 2V2)
# ─────────────────────────────────────────────────────────────────────────────
class Test33_Preview(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test33_preview_controller()
        self.add(build_court())

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set_width(width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(players, sh)

        total_real = ctrl.time_warp.real_duration
        self.play(t_real.animate.set_value(total_real), run_time=total_real, rate_func=linear)


class Test33_Opening(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_doubles_rigs()
        court = build_court()

        title = Text("STICKMAN BADMINTON", font=MONO_FONT, font_size=44, color=INK_BLACK, weight=BOLD).move_to(UP * 6.50)
        sub = Text("MEN'S DOUBLES  •  2V2", font=MONO_FONT, font_size=22, color=ACCENT_RED, weight=BOLD).next_to(title, DOWN, buff=0.14)

        b1 = rigs["B1"].build_mobject(np.array([-1.15, 2.55, 0.0]), POSES_V3["ready"], facing_x=-1.0)
        b2 = rigs["B2"].build_mobject(np.array([1.15,  2.55, 0.0]), POSES_V3["ready"], facing_x=-1.0)
        a1 = rigs["A1"].build_mobject(np.array([-1.35,-3.15, 0.0]), POSES_V3["ready"], facing_x=1.0)
        a2 = rigs["A2"].build_mobject(np.array([1.35, -3.15, 0.0]), POSES_V3["ready"], facing_x=1.0)

        self.play(FadeIn(court), Write(title), FadeIn(sub), run_time=0.8)
        self.play(FadeIn(b1, b2, shift=DOWN * 0.2), FadeIn(a1, a2, shift=UP * 0.2), run_time=0.6)
        self.play(FadeOut(title, sub), run_time=0.6)


class Test33_FullDoubles(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test33_full_controller()
        self.add(build_court())

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set_width(width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(players, sh)

        tag_rally = _make_tag("DOUBLES RALLY", SUBTLE_GRAY)
        tag_smash = _make_tag("SMASH", ACCENT_RED)
        tag_climax = _make_tag("CLIMAX", ACCENT_RED)

        total_real = ctrl.time_warp.real_duration
        self.play(t_real.animate.set_value(0.5), FadeIn(tag_rally, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(1.8), run_time=1.3, rate_func=linear)
        self.play(t_real.animate.set_value(2.3), FadeOut(tag_rally), run_time=0.5, rate_func=linear)

        self.play(t_real.animate.set_value(14.8), run_time=12.5, rate_func=linear)
        self.play(t_real.animate.set_value(15.3), FadeIn(tag_smash, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(16.3), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(16.8), FadeOut(tag_smash), run_time=0.5, rate_func=linear)

        self.play(t_real.animate.set_value(33.5), run_time=16.7, rate_func=linear)
        self.play(t_real.animate.set_value(34.0), FadeIn(tag_climax, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(35.2), run_time=1.2, rate_func=linear)
        self.play(t_real.animate.set_value(35.7), FadeOut(tag_climax), run_time=0.5, rate_func=linear)

        self.play(t_real.animate.set_value(total_real), run_time=total_real - 35.7, rate_func=linear)


class Test33_Ending(Scene):
    """Team B (Red, Far) celebrates doubles victory + minimalist LIKE & FOLLOW outro."""
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_doubles_rigs()
        self.add(build_court())

        tr_b1 = CausalTrack(rigs["B1"], [
            TrackPoint(0.0, (-0.80, 1.80), "standing",       -1.0, "smooth"),
            TrackPoint(0.8, (-0.80, 1.80), "celebrate_rise", -1.0, "smooth"),
            TrackPoint(1.6, (-0.80, 1.80), "celebrate_peak", -1.0, "decel"),
            TrackPoint(4.5, (-0.80, 1.80), "celebrate_peak", -1.0, "smooth"),
        ])
        tr_b2 = CausalTrack(rigs["B2"], [
            TrackPoint(0.0, (0.35, 2.55), "standing",       -1.0, "smooth"),
            TrackPoint(0.9, (0.35, 2.55), "celebrate_rise", -1.0, "smooth"),
            TrackPoint(1.7, (0.35, 2.55), "celebrate_peak", -1.0, "decel"),
            TrackPoint(4.5, (0.35, 2.55), "celebrate_peak", -1.0, "smooth"),
        ])
        tr_a1 = CausalTrack(rigs["A1"], [
            TrackPoint(0.0, (-0.95, -2.85), "standing", -1.0, "smooth"),
            TrackPoint(4.5, (-0.85, -2.85), "standing", -1.0, "smooth"),
        ])
        tr_a2 = CausalTrack(rigs["A2"], [
            TrackPoint(0.0, (1.15, -3.15), "standing", 1.0, "smooth"),
            TrackPoint(4.5, (1.05, -3.15), "standing", 1.0, "smooth"),
        ])

        t = ValueTracker(0.0)
        p_grp = always_redraw(lambda: VGroup(
            tr_b2.build_at(t.get_value()),
            tr_b1.build_at(t.get_value()),
            tr_a1.build_at(t.get_value()),
            tr_a2.build_at(t.get_value()),
        ))
        shuttle_settled = build_shuttlecock_v3(np.array([-2.31, -2.95, 0.0]), np.array([-0.2, -1.0, 0.0]), scale=1.22)
        self.add(p_grp, shuttle_settled)

        heart = VGroup(
            Circle(radius=0.14, color=ACCENT_RED, fill_color=ACCENT_RED, fill_opacity=1.0).move_to(np.array([-0.11, 0.08, 0.0])),
            Circle(radius=0.14, color=ACCENT_RED, fill_color=ACCENT_RED, fill_opacity=1.0).move_to(np.array([0.11, 0.08, 0.0])),
            Polygon(
                np.array([-0.24, 0.04, 0.0]),
                np.array([0.24, 0.04, 0.0]),
                np.array([0.0, -0.24, 0.0]),
                color=ACCENT_RED, fill_color=ACCENT_RED, fill_opacity=1.0, stroke_width=1.0,
            ),
        ).scale(1.15)
        like_text = Text("LIKE & FOLLOW", font=MONO_FONT, font_size=34, color=INK_BLACK, weight=BOLD)
        cta_row = VGroup(heart, like_text).arrange(RIGHT, buff=0.28).move_to(UP * 6.40)
        cta_sub = Text("FOR MORE RALLIES", font=MONO_FONT, font_size=20, color=SUBTLE_GRAY, weight=BOLD).next_to(cta_row, DOWN, buff=0.20)
        cta_line = Line(LEFT * 2.1, RIGHT * 2.1, color=ACCENT_RED, stroke_width=3.5).next_to(cta_sub, DOWN, buff=0.18)

        self.play(
            t.animate.set_value(1.6),
            FadeIn(heart, scale=0.6), Write(like_text), FadeIn(cta_sub, shift=UP * 0.12), Create(cta_line),
            run_time=1.6,
        )
        self.play(t.animate.set_value(2.4), heart.animate.scale(1.22), run_time=0.4, rate_func=there_and_back)
        self.play(t.animate.set_value(4.5), run_time=2.5, rate_func=linear)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.0)
        self.wait(0.5)


class Test33_Thumbnail(Scene):
    """1080x1920 Vertical 2v2 Cover: Doubles Jump Smash vs Diving Defense!"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_doubles_rigs()
        self.add(build_court())

        pB2 = rigs["B2"].build_mobject(np.array([0.45,  1.85, 0.0]), POSES_V3["smash_contact"], facing_x=-1.0)
        pB1 = rigs["B1"].build_mobject(np.array([-1.05, 1.35, 0.0]), POSES_V3["ready"],         facing_x=-1.0)
        pA1 = rigs["A1"].build_mobject(np.array([-0.85,-2.65, 0.0]), POSES_V3["dive_reach"],    facing_x=-1.0)
        pA2 = rigs["A2"].build_mobject(np.array([1.35, -3.20, 0.0]), POSES_V3["defense_low"],   facing_x=1.0)

        contact_pt = pB2.racket_head_center
        target_pt = np.array([-1.55, -2.55, 0.0])

        slines = build_speed_lines(target_pt - contact_pt, (contact_pt + target_pt) * 0.5, opacity=0.82, color=ACCENT_RED, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.22, color=ACCENT_RED, max_radius=1.18, n_rays=12)
        trail = Line(contact_pt, contact_pt + (target_pt - contact_pt) * 0.42, color=ACCENT_RED, stroke_width=7.0, stroke_opacity=0.65)
        shuttle = build_shuttlecock_v3(contact_pt + (target_pt - contact_pt) * 0.44, target_pt - contact_pt, scale=1.60)

        kicker_bg = RoundedRectangle(
            corner_radius=0.14, width=4.3, height=0.60,
            fill_color=ACCENT_RED, fill_opacity=1.0, stroke_width=0,
        ).move_to(np.array([0.0, 7.25, 0.0]))
        kicker = Text("2V2 INSANE RALLY!", font=MONO_FONT, font_size=24, color=WHITE, weight=BOLD).move_to(kicker_bg)

        main_title = Text("STICKMAN", font=MONO_FONT, font_size=60, color=INK_BLACK, weight=BOLD).move_to(np.array([0.0, 6.32, 0.0]))
        sub_title = Text("BADMINTON", font=MONO_FONT, font_size=48, color=ACCENT_RED, weight=BOLD).next_to(main_title, DOWN, buff=0.10)

        self.add(pB2, pB1, slines, trail, burst, pA1, pA2, shuttle, kicker_bg, kicker, main_title, sub_title)


# ─────────────────────────────────────────────────────────────────────────────
# BUILD CLI
# ─────────────────────────────────────────────────────────────────────────────
def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def build_preview():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "540,960", "--fps", "30", "v3/match_test33.py", "Test33_Preview"])
    silent_mp4 = "media/videos/match_test33/960p30/Test33_Preview.mp4"

    ctrl, _ = build_test33_preview_controller()
    events = ctrl.extract_stylized_audio_events(scene_real_offset=0.0)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = f"{OUT_DIR}/audio_preview.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/preview_v3.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    fps_sample = 16.0 / max(1.0, dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=270:480,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=22:fontcolor=red:box=1:boxcolor=white@0.85,tile=4x4",
        "-frames:v", "1", f"{OUT_DIR}/preview_review.jpg", "-loglevel", "error",
    ])
    print(f"=== BUILT {out_mp4} ({dur:.2f}s) ===")


def build_final():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    scenes = ["Test33_Opening", "Test33_FullDoubles", "Test33_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", "v3/match_test33.py", *scenes])

    concat_file = f"{OUT_DIR}/concat.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../media/videos/match_test33/1920p30/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_final.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    ctrl, _ = build_test33_full_controller()
    events = ctrl.extract_stylized_audio_events(scene_real_offset=2.0)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = f"{OUT_DIR}/audio_final.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v3_full.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    os.remove(silent_mp4)

    fps_sample = 24.0 / max(1.0, dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=red:box=1:boxcolor=white@0.85,tile=6x4",
        "-frames:v", "1", f"{OUT_DIR}/final_review.jpg", "-loglevel", "error",
    ])

    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


def build_thumb():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "1080,1920", "--format=png", "-s", "v3/match_test33.py", "Test33_Thumbnail"])
    _run(["cp", "media/images/match_test33/Test33_Thumbnail_ManimCE_v0.22.1.png", f"{OUT_DIR}/thumbnail_v3.png"])
    print(f"=== BUILT {OUT_DIR}/thumbnail_v3.png ===")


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

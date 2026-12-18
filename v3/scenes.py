"""
v3/scenes.py — Stickman Badminton V3.0 Scenes (Unified Causal Timeline).

- V3_Preview (10.0s standalone preview):
    Rally exchange -> 7-phase Smash with contact -> 7-phase Dive Save & Recovery.
- Full V3.0 Video (~38.0s total):
    1. V3_Opening      (0.0s  -  2.0s,  2.0s)
    2. V3_FullMatch    (2.0s  - 32.5s, 30.5s) — ONE continuous MatchController across
       Rally -> Smash -> Defensive Dive Save -> Finishing Smash -> Miss Reach -> Floor Double Bounce ("IN")!
    3. V3_Ending       (32.5s - 38.0s,  5.5s) — Celebration + POINT • PLAYER A + clean outro.
"""

import os
import sys
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
from manim import *

from v2.camera import CameraController, CameraKeyframe, CameraShake
from v3 import ACCENT_RED, BG_COLOR, INK_BLACK, MONO_FONT, SUBTLE_GRAY
from v3.match_controller import MatchController, RallyShot, SlowMoWindow
from v3.objects import build_court, build_shuttlecock_v3
from v3.rig import POSES_V3, StickmanRigV3

config.frame_width = 9.0
config.frame_height = 16.0


def make_rigs_v3():
    rig_a = StickmanRigV3(scale=1.05, accent_color=None, stroke_w=5.4)
    rig_b = StickmanRigV3(scale=0.82, accent_color=ACCENT_RED, stroke_w=5.2)
    return rig_a, rig_b


def build_preview_controller() -> tuple[MatchController, CameraController]:
    """10.0s focused preview: Rally exchange -> 7-phase Smash -> 7-phase Dive Save."""
    rig_a, rig_b = make_rigs_v3()
    shots = [
        RallyShot(0.30, "B", (0.5,  2.7), -1.0, "clear",         apex_boost=1.75, drag=0.48),
        RallyShot(1.85, "A", (1.1, -2.5),  1.0, "lunge_right",   apex_boost=1.55, drag=0.52),
        RallyShot(3.25, "B", (0.6,  2.6), -1.0, "clear",         apex_boost=1.95, drag=0.45),
        # 7/8-phase Smash by Player A at sim t=5.20
        RallyShot(5.20, "A", (0.2, -3.3),  1.0, "smash",         apex_boost=0.35, drag=0.24),
        RallyShot(6.05, "B", (-0.1, 2.6), -1.0, "defense_block", apex_boost=1.30, drag=0.50),
        RallyShot(7.15, "A", (-1.0,-2.3),  1.0, "lunge_left",    apex_boost=1.05, drag=0.45),
        # 7-phase Dive Save by Player B at sim t=9.00
        RallyShot(9.00, "B", (1.15, 1.48), 1.0, "dive_save",     apex_boost=2.10, drag=0.50),
    ]
    # Sim 10.6s -> brief slow-mo on Smash contact [5.00, 5.40] (+0.4s) & Dive contact [8.80, 9.20] (+0.4s)
    # Wait: keep total real duration right at 11.4s (within 8-12s spec!)
    slow = [
        SlowMoWindow(5.00, 5.40, stretch_factor=2.0),
        SlowMoWindow(8.80, 9.20, stretch_factor=2.0),
    ]
    ctrl = MatchController(rig_a, rig_b, shots, sim_duration=10.6, slow_windows=slow)
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00, (0.0,  0.0), 1.00),
            CameraKeyframe(3.25, (0.1,  0.1), 0.96),
            CameraKeyframe(5.20, (0.15,-0.5), 0.84),
            CameraKeyframe(6.20, (0.0,  0.2), 0.92),
            CameraKeyframe(9.00, (0.50, 0.95),0.83),
            CameraKeyframe(10.6, (0.0,  0.0), 0.96),
        ],
        shakes=[CameraShake(t_start=5.20, duration=0.28, amplitude=0.13)],
    )
    return ctrl, cam


def build_full_match_controller() -> tuple[MatchController, CameraController]:
    """
    ONE continuous 30.5s MatchController covering the full rally:
      - Rally (sim 0.0 - 11.5s)
      - 7/8-phase Smash (sim 11.5 - 17.5s)
      - 7-phase Defensive Dive Save (sim 17.5 - 23.0s)
      - Finishing Smash -> Opponent Miss Reach -> Floor Double Bounce 'IN' (sim 23.0 - 29.1s)
    Real duration with 2 brief slow-mo windows (+1.4s total) = 30.5s!
    """
    rig_a, rig_b = make_rigs_v3()
    shots = [
        # ── RALLY PHASE ─────────────────────────────────────────────────────
        RallyShot(0.30,  "B", (0.5,   2.7), -1.0, "clear",         apex_boost=1.80, drag=0.48),
        RallyShot(2.00,  "A", (1.2,  -2.4),  1.0, "lunge_right",   apex_boost=1.40, drag=0.52),
        RallyShot(3.85,  "B", (-0.6,  1.6), -1.0, "lunge_right",   apex_boost=1.15, drag=0.46),
        RallyShot(5.65,  "A", (-1.3, -1.8),  1.0, "lunge_left",    apex_boost=1.50, drag=0.52),
        RallyShot(7.55,  "B", (1.35,  2.5),  1.0, "lunge_right",   apex_boost=1.75, drag=0.52),
        RallyShot(9.45,  "A", (-1.55,-3.1),  1.0, "lunge_left",    apex_boost=1.95, drag=0.48),
        RallyShot(11.35, "B", (0.75,  2.7), -1.0, "clear",         apex_boost=1.90, drag=0.45),

        # ── SMASH PHASE (7/8-phase continuous smash by A at t=14.05) ────────
        RallyShot(14.05, "A", (0.25, -3.3),  1.0, "smash",         apex_boost=0.35, drag=0.24),
        RallyShot(14.90, "B", (-0.1,  2.6), -1.0, "defense_block", apex_boost=1.75, drag=0.52),

        # ── DEFENSIVE DIVE SAVE PHASE (7-phase dive by B at t=19.80) ────────
        RallyShot(17.45, "A", (-1.15,-2.4),  1.0, "lunge_left",    apex_boost=1.05, drag=0.45),
        RallyShot(19.80, "B", (1.15,  1.48), 1.0, "dive_save",     apex_boost=2.25, drag=0.48),

        # ── FINISHING SMASH -> MISS REACH -> FLOOR DOUBLE BOUNCE ('IN') ─────
        RallyShot(
            t_contact=23.20,
            hitter="A",
            hitter_pos=(0.15, -2.95),
            hitter_facing=1.0,
            shot_type="smash",
            apex_boost=0.32,
            drag=0.22,
            t_floor_land=24.25,
            floor_pos=(-1.65, 2.85),
            loser_miss_pos=(-0.72, 2.38),
            loser_miss_facing=-1.0,
        ),
    ]

    slow = [
        SlowMoWindow(13.80, 14.30, stretch_factor=2.2),  # +0.60s on Smash contact
        SlowMoWindow(19.55, 20.15, stretch_factor=2.333),# +0.80s on Dive Save contact
    ]
    # sim_duration = 28.10s + 1.40s slow-mo = 29.50s real!
    ctrl = MatchController(rig_a, rig_b, shots, sim_duration=28.10, slow_windows=slow)

    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(4.00,  (-0.15, 0.20), 0.96),
            CameraKeyframe(8.00,  (0.15,  0.10), 0.96),
            CameraKeyframe(12.20, (0.05, -0.25), 0.94),
            CameraKeyframe(14.05, (0.15, -0.55), 0.84),  # Subtle zoom on Smash
            CameraKeyframe(15.20, (0.0,   0.25), 0.92),
            CameraKeyframe(18.20, (0.25,  0.65), 0.90),
            CameraKeyframe(19.80, (0.55,  1.05), 0.82),  # Safe-area zoom on Dive Save
            CameraKeyframe(21.60, (0.10,  0.20), 0.94),
            CameraKeyframe(23.20, (0.05, -0.40), 0.85),  # Finishing Smash
            CameraKeyframe(24.35, (-0.35, 0.85), 0.86),  # Track floor landing & miss reach!
            CameraKeyframe(26.60, (0.0,   0.0),  1.00),
            CameraKeyframe(28.10, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=14.05, duration=0.28, amplitude=0.13),
            CameraShake(t_start=23.20, duration=0.32, amplitude=0.14),
        ],
    )
    return ctrl, cam


def _make_tag(text: str, color: str) -> Text:
    t = Text(text, font=MONO_FONT, font_size=28, color=color, weight=BOLD)
    t.move_to(np.array([0.0, 6.45, 0.0]))
    return t


# ─────────────────────────────────────────────────────────────────────────────
# STANDALONE 10s PREVIEW SCENE (Phase 4 & 5 Verification)
# ─────────────────────────────────────────────────────────────────────────────
class V3_Preview(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_preview_controller()
        court = build_court()
        self.add(court)

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())

        # Attach camera driven by simulation time
        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set_width(width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        pB = always_redraw(lambda: ctrl.track_b.build_at(t_sim_fn()))
        pA = always_redraw(lambda: ctrl.track_a.build_at(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(pB, pA, sh)

        total_real = ctrl.time_warp.real_duration
        self.play(t_real.animate.set_value(total_real), run_time=total_real, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# FULL VIDEO SCENE 1: OPENING (0.0s – 2.0s)
# ─────────────────────────────────────────────────────────────────────────────
class V3_Opening(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs_v3()
        court = build_court()

        title = Text("STICKMAN BADMINTON", font=MONO_FONT, font_size=44, color=INK_BLACK, weight=BOLD).move_to(UP * 6.45)
        underline = Line(LEFT * 3.0, RIGHT * 3.0, color=ACCENT_RED, stroke_width=4.0).next_to(title, DOWN, buff=0.16)

        pA = rig_a.build_mobject(np.array([-0.4, -3.3, 0.0]), POSES_V3["ready"], facing_x=1.0)
        pB = rig_b.build_mobject(np.array([0.5, 2.7, 0.0]), POSES_V3["overhead_prep"], facing_x=-1.0)

        self.play(FadeIn(court), Write(title), Create(underline), run_time=0.8)
        self.play(FadeIn(pA, shift=UP * 0.2), FadeIn(pB, shift=DOWN * 0.2), run_time=0.6)
        self.play(FadeOut(title, underline), run_time=0.6)


# ─────────────────────────────────────────────────────────────────────────────
# FULL VIDEO SCENE 2: UNIFIED CONTINUOUS MATCH (2.0s – 31.5s, 29.5s real)
# ─────────────────────────────────────────────────────────────────────────────
class V3_FullMatch(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_full_match_controller()
        court = build_court()
        self.add(court)

        t_real = ValueTracker(0.0)
        t_sim_fn = lambda: ctrl.time_warp.real_to_sim(t_real.get_value())

        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim_fn())
            frame.set_width(width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)

        pB = always_redraw(lambda: ctrl.track_b.build_at(t_sim_fn()))
        pA = always_redraw(lambda: ctrl.track_a.build_at(t_sim_fn()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim_fn()))
        self.add(pB, pA, sh)

        # Transient, non-repeating phase labels synced to real timeline
        tag_rally = _make_tag("RALLY", SUBTLE_GRAY)
        tag_smash = _make_tag("SMASH", ACCENT_RED)
        tag_climax = _make_tag("CLIMAX", ACCENT_RED)

        total_real = ctrl.time_warp.real_duration  # 29.50s
        # 0.0 -> 2.0s: RALLY tag appears once
        self.play(t_real.animate.set_value(0.5), FadeIn(tag_rally, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(1.8), run_time=1.3, rate_func=linear)
        self.play(t_real.animate.set_value(2.3), FadeOut(tag_rally), run_time=0.5, rate_func=linear)

        # 2.3 -> 12.6s: Rally continues seamlessly
        self.play(t_real.animate.set_value(12.6), run_time=10.3, rate_func=linear)

        # 12.6 -> 14.5s: SMASH tag during jump/contact
        self.play(t_real.animate.set_value(13.1), FadeIn(tag_smash, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(14.1), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(14.6), FadeOut(tag_smash), run_time=0.5, rate_func=linear)

        # 14.6 -> 18.2s: Defense block -> Net drop
        self.play(t_real.animate.set_value(18.2), run_time=3.6, rate_func=linear)

        # 18.2 -> 20.1s: CLIMAX tag for Dive Save
        self.play(t_real.animate.set_value(18.7), FadeIn(tag_climax, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(19.7), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(20.2), FadeOut(tag_climax), run_time=0.5, rate_func=linear)

        # 20.2 -> 29.5s: Dive recovery -> Finishing Smash -> Miss Reach -> Double Bounce 'IN'
        self.play(t_real.animate.set_value(total_real), run_time=total_real - 20.2, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# FULL VIDEO SCENE 3: ENDING (31.5s – 37.5s, 6.0s real)
# Appears ONLY AFTER floor bounce & miss-reach visually prove Player A won!
# ─────────────────────────────────────────────────────────────────────────────
class V3_Ending(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs_v3()
        court = build_court()
        self.add(court)

        # Continue smoothly from end positions of V3_FullMatch
        from v3.match_controller import CausalTrack, TrackPoint
        track_a = CausalTrack(rig_a, [
            TrackPoint(0.0, (0.0, -2.9), "standing",       1.0, "smooth"),
            TrackPoint(0.8, (0.0, -2.9), "celebrate_rise", 1.0, "smooth"),
            TrackPoint(1.6, (0.0, -2.9), "celebrate_peak", 1.0, "decel"),
            TrackPoint(4.5, (0.0, -2.9), "celebrate_peak", 1.0, "smooth"),
        ])
        track_b = CausalTrack(rig_b, [
            TrackPoint(0.0, (-0.58, 2.38), "standing", -1.0, "smooth"),
            TrackPoint(4.5, (-0.52, 2.40), "standing", -1.0, "smooth"),
        ])

        t = ValueTracker(0.0)
        pB = always_redraw(lambda: track_b.build_at(t.get_value()))
        pA = always_redraw(lambda: track_a.build_at(t.get_value()))
        # Settled shuttlecock remains visible where it landed on B's court
        shuttle_settled = build_shuttlecock_v3(np.array([-2.11, 2.85, 0.0]), np.array([-0.2, -1.0, 0.0]), scale=1.22)
        self.add(pB, pA, shuttle_settled)

        # Minimalist Like / Follow outro (replaces POINT & version text)
        heart = VGroup(
            Circle(radius=0.14, color=ACCENT_RED, fill_color=ACCENT_RED, fill_opacity=1.0).move_to(np.array([-0.11, 0.08, 0.0])),
            Circle(radius=0.14, color=ACCENT_RED, fill_color=ACCENT_RED, fill_opacity=1.0).move_to(np.array([0.11, 0.08, 0.0])),
            Polygon(
                np.array([-0.24, 0.04, 0.0]),
                np.array([0.24, 0.04, 0.0]),
                np.array([0.0, -0.24, 0.0]),
                color=ACCENT_RED,
                fill_color=ACCENT_RED,
                fill_opacity=1.0,
                stroke_width=1.0,
            ),
        ).scale(1.15)
        like_text = Text("LIKE & FOLLOW", font=MONO_FONT, font_size=34, color=INK_BLACK, weight=BOLD)
        cta_row = VGroup(heart, like_text).arrange(RIGHT, buff=0.28).move_to(UP * 6.40)
        cta_sub = Text("FOR MORE RALLIES", font=MONO_FONT, font_size=20, color=SUBTLE_GRAY, weight=BOLD).next_to(cta_row, DOWN, buff=0.20)
        cta_line = Line(LEFT * 2.1, RIGHT * 2.1, color=ACCENT_RED, stroke_width=3.5).next_to(cta_sub, DOWN, buff=0.18)

        self.play(
            t.animate.set_value(1.6),
            FadeIn(heart, scale=0.6),
            Write(like_text),
            FadeIn(cta_sub, shift=UP * 0.12),
            Create(cta_line),
            run_time=1.6,
        )
        # Subtle pulse on the Like heart icon
        self.play(
            t.animate.set_value(2.4),
            heart.animate.scale(1.22),
            run_time=0.4,
            rate_func=there_and_back,
        )
        self.play(t.animate.set_value(4.5), run_time=2.5, rate_func=linear)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.0)
        self.wait(0.5)


# ─────────────────────────────────────────────────────────────────────────────
# THUMBNAIL SCENE (1080x1920 PNG — High-CTR Vertical Shorts/TikTok Cover)
# ─────────────────────────────────────────────────────────────────────────────
class V3_Thumbnail(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs_v3()
        court = build_court()
        self.add(court)

        # Dynamic action freeze: Player A mid-air Smash Contact vs Player B Dive Reach!
        pos_a = np.array([-0.15, -3.15, 0.0])
        pos_b = np.array([1.05, 1.55, 0.0])

        pA = rig_a.build_mobject(pos_a, POSES_V3["smash_contact"], facing_x=1.0)
        pB = rig_b.build_mobject(pos_b, POSES_V3["dive_reach"], facing_x=1.0)

        contact_pt = pA.racket_head_center
        target_pt = np.array([1.55, 1.85, 0.0])

        # Speed lines + bold crimson impact burst + motion trail + oversized hero shuttle
        from v3.objects import build_impact_burst, build_speed_lines
        slines = build_speed_lines(target_pt - contact_pt, (contact_pt + target_pt) * 0.5, opacity=0.85, color=ACCENT_RED, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.22, color=ACCENT_RED, max_radius=1.35, n_rays=12)
        trail = Line(contact_pt, contact_pt + (target_pt - contact_pt) * 0.36, color=ACCENT_RED, stroke_width=7.5, stroke_opacity=0.65)
        shuttle = build_shuttlecock_v3(
            contact_pt + (target_pt - contact_pt) * 0.38,
            target_pt - contact_pt,
            scale=1.65,
        )

        # High-CTR minimalist title block in upper safe area (clear breathing room above court baseline)
        kicker_bg = RoundedRectangle(
            corner_radius=0.14, width=3.9, height=0.60,
            fill_color=ACCENT_RED, fill_opacity=1.0, stroke_width=0,
        ).move_to(np.array([0.0, 7.25, 0.0]))
        kicker = Text("INSANE RALLY!", font=MONO_FONT, font_size=26, color=WHITE, weight=BOLD).move_to(kicker_bg)

        main_title = Text("STICKMAN", font=MONO_FONT, font_size=60, color=INK_BLACK, weight=BOLD).move_to(np.array([0.0, 6.32, 0.0]))
        sub_title = Text("BADMINTON", font=MONO_FONT, font_size=48, color=ACCENT_RED, weight=BOLD).next_to(main_title, DOWN, buff=0.10)

        self.add(pB, slines, trail, burst, pA, shuttle, kicker_bg, kicker, main_title, sub_title)

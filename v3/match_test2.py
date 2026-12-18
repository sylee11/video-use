"""
v3/match_test2.py — Stickman Badminton V3.0 for input/test2.mp4 (Men's Singles).

Outputs cleanly into output/test2/:
  - output/test2/preview_v3.mp4   (11.4s focused preview)
  - output/test2/final_v3.mp4     (1080x1920 @ 30fps + auto-synced stereo audio)
  - output/test2/thumbnail_v3.png (1080x1920 vertical cover)

Usage:
  ./.manim-env/bin/python -m v3.match_test2 preview
  ./.manim-env/bin/python -m v3.match_test2 final
  ./.manim-env/bin/python -m v3.match_test2 thumb
"""

import os
import subprocess
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
from manim import *

from v2.audio import render_audio_track
from v2.camera import CameraController, CameraKeyframe, CameraShake
from v3 import ACCENT_RED, BG_COLOR, INK_BLACK, MONO_FONT, SUBTLE_GRAY
from v3.match_controller import CausalTrack, MatchController, RallyShot, SlowMoWindow, TrackPoint
from v3.objects import build_court, build_impact_burst, build_shuttlecock_v3, build_speed_lines
from v3.rig import POSES_V3, StickmanRigV3

config.frame_width = 9.0
config.frame_height = 16.0

OUT_DIR = "output/test2"


def make_rigs_test2():
    """Matches input/test2.mp4 jerseys: Near player (A) = Red accent, Far player (B, Popov) = Black."""
    rig_a = StickmanRigV3(scale=1.05, accent_color=ACCENT_RED, stroke_w=5.4)
    rig_b = StickmanRigV3(scale=0.82, accent_color=None, stroke_w=5.2)
    return rig_a, rig_b


def _make_tag(text: str, color: str) -> Text:
    t = Text(text, font=MONO_FONT, font_size=28, color=color, weight=BOLD)
    t.move_to(np.array([0.0, 6.45, 0.0]))
    return t


def build_test2_preview_controller() -> tuple[MatchController, CameraController]:
    """11.4s focused preview: Rally -> A's Smash -> B's Dive Save -> B's Winning Jump Smash."""
    rig_a, rig_b = make_rigs_test2()
    shots = [
        RallyShot(0.30, "A", (1.05, -2.5),  1.0, "lunge_right",   apex_boost=1.60, drag=0.50),
        RallyShot(1.85, "B", (-0.8,  2.5), -1.0, "clear",         apex_boost=1.85, drag=0.46),
        # Player A (Red, near) Jump Smash at t=3.85
        RallyShot(3.85, "A", (0.15, -3.3),  1.0, "smash",         apex_boost=0.35, drag=0.24),
        # Player B (Black, far) low defense block
        RallyShot(4.70, "B", (0.95,  2.4),  1.0, "defense_block", apex_boost=1.40, drag=0.50),
        RallyShot(5.90, "A", (-1.15,-2.1),  1.0, "lunge_left",    apex_boost=1.05, drag=0.45),
        # Player B (Black, far) 7-phase Dive Save to his left at t=7.75!
        RallyShot(7.75, "B", (-1.15, 1.55),-1.0, "dive_save",     apex_boost=2.10, drag=0.50),
        RallyShot(9.65, "A", (-0.85,-2.8),  1.0, "lunge_left",    apex_boost=1.90, drag=0.48),
    ]
    slow = [
        SlowMoWindow(3.65, 4.05, stretch_factor=2.0),
        SlowMoWindow(7.55, 7.95, stretch_factor=2.0),
    ]
    ctrl = MatchController(
        rig_a, rig_b, shots, sim_duration=10.6, slow_windows=slow,
        initial_pos_a=(0.4, -3.1), initial_pos_b=(-0.4, 2.5),
    )
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00, (0.0,  0.0),  1.00),
            CameraKeyframe(3.85, (0.10,-0.50), 0.84),
            CameraKeyframe(5.20, (0.20, 0.25), 0.92),
            CameraKeyframe(7.75, (-0.50,0.95), 0.83),
            CameraKeyframe(10.6, (0.0,  0.0),  0.96),
        ],
        shakes=[CameraShake(t_start=3.85, duration=0.28, amplitude=0.13)],
    )
    return ctrl, cam


def build_test2_full_controller() -> tuple[MatchController, CameraController]:
    """
    Continuous ~29.5s real MatchController recreating input/test2.mp4 (47.0s - 63.8s):
      - High-tempo Rally (0.0 - 11.5s)
      - Player A (Red, near) Smash 1 (t=13.95s) & B's block
      - Player B (Black, far) 7-phase Dive Save (t=19.25s)
      - Player B (Black, far) Winning Jump Smash (t=23.25s) -> Player A Miss Reach -> Floor Double Bounce 'IN'
    """
    rig_a, rig_b = make_rigs_test2()
    shots = [
        # ── RALLY PHASE (47.0s - 54.9s) ─────────────────────────────────────
        RallyShot(0.30,  "B", (-0.4,  2.6), -1.0, "clear",         apex_boost=1.75, drag=0.48),
        RallyShot(2.05,  "A", (-1.1, -2.5),  1.0, "lunge_left",    apex_boost=1.55, drag=0.52),
        RallyShot(3.90,  "B", (0.75,  2.5),  1.0, "clear",         apex_boost=1.80, drag=0.48),
        RallyShot(5.75,  "A", (1.35, -2.6),  1.0, "lunge_right",   apex_boost=1.45, drag=0.52),
        RallyShot(7.60,  "B", (-0.65, 1.8), -1.0, "lunge_right",   apex_boost=1.25, drag=0.48),
        RallyShot(9.45,  "A", (-1.25,-1.9),  1.0, "lunge_left",    apex_boost=1.75, drag=0.50),
        RallyShot(11.35, "B", (0.55,  2.7), -1.0, "clear",         apex_boost=1.95, drag=0.46),

        # ── SMASH 1 BY PLAYER A (RED, NEAR) AT t=13.95 ──────────────────────
        RallyShot(13.95, "A", (0.15, -3.3),  1.0, "smash",         apex_boost=0.35, drag=0.24),
        RallyShot(14.80, "B", (0.95,  2.4),  1.0, "defense_block", apex_boost=1.65, drag=0.50),

        # ── DEFENSIVE DIVE SAVE BY PLAYER B (BLACK, FAR) AT t=19.25 ─────────
        RallyShot(17.05, "A", (-1.15,-2.1),  1.0, "lunge_left",    apex_boost=1.05, drag=0.45),
        RallyShot(19.25, "B", (-1.15, 1.55),-1.0, "dive_save",     apex_boost=2.15, drag=0.48),

        # ── COUNTER & WINNING JUMP SMASH BY PLAYER B (POPOV) AT t=23.25 ─────
        RallyShot(21.10, "A", (-0.95,-2.9),  1.0, "lunge_left",    apex_boost=1.95, drag=0.48),
        RallyShot(
            t_contact=23.25,
            hitter="B",
            hitter_pos=(0.25, 2.75),
            hitter_facing=-1.0,
            shot_type="smash",
            apex_boost=0.30,
            drag=0.22,
            t_floor_land=24.30,
            floor_pos=(1.85, -3.05),
            loser_miss_pos=(0.95, -2.85),
            loser_miss_facing=1.0,
        ),
    ]

    slow = [
        SlowMoWindow(13.70, 14.20, stretch_factor=2.2),   # +0.60s on Smash 1
        SlowMoWindow(19.00, 19.60, stretch_factor=2.333), # +0.80s on Dive Save
    ]
    ctrl = MatchController(
        rig_a, rig_b, shots, sim_duration=28.10, slow_windows=slow,
        initial_pos_a=(0.3, -3.2), initial_pos_b=(-0.4, 2.6),
    )

    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(5.75,  (0.25, -0.25), 0.95),
            CameraKeyframe(9.45,  (-0.20,-0.15), 0.95),
            CameraKeyframe(13.95, (0.10, -0.55), 0.84),  # Subtle zoom on A's Smash
            CameraKeyframe(15.20, (0.20,  0.25), 0.92),
            CameraKeyframe(19.25, (-0.50, 0.95), 0.82),  # Safe-area zoom on B's Dive Save
            CameraKeyframe(21.40, (0.0,   0.20), 0.94),
            CameraKeyframe(23.25, (0.15,  0.65), 0.84),  # Winning Jump Smash by B!
            CameraKeyframe(24.45, (0.45, -0.85), 0.85),  # Track A's miss-reach & floor IN!
            CameraKeyframe(26.60, (0.0,   0.0),  1.00),
            CameraKeyframe(28.10, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=13.95, duration=0.28, amplitude=0.13),
            CameraShake(t_start=23.25, duration=0.34, amplitude=0.14),
        ],
    )
    return ctrl, cam


# ─────────────────────────────────────────────────────────────────────────────
# SCENES FOR input/test2.mp4
# ─────────────────────────────────────────────────────────────────────────────
class Test2_Preview(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test2_preview_controller()
        self.add(build_court())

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

        total_real = ctrl.time_warp.real_duration
        self.play(t_real.animate.set_value(total_real), run_time=total_real, rate_func=linear)


class Test2_Opening(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs_test2()
        court = build_court()

        title = Text("STICKMAN BADMINTON", font=MONO_FONT, font_size=44, color=INK_BLACK, weight=BOLD).move_to(UP * 6.45)
        underline = Line(LEFT * 3.0, RIGHT * 3.0, color=ACCENT_RED, stroke_width=4.0).next_to(title, DOWN, buff=0.16)

        pA = rig_a.build_mobject(np.array([0.3, -3.2, 0.0]), POSES_V3["ready"], facing_x=1.0)
        pB = rig_b.build_mobject(np.array([-0.4, 2.6, 0.0]), POSES_V3["overhead_prep"], facing_x=-1.0)

        self.play(FadeIn(court), Write(title), Create(underline), run_time=0.8)
        self.play(FadeIn(pA, shift=UP * 0.2), FadeIn(pB, shift=DOWN * 0.2), run_time=0.6)
        self.play(FadeOut(title, underline), run_time=0.6)


class Test2_FullMatch(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test2_full_controller()
        self.add(build_court())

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

        tag_rally = _make_tag("RALLY", SUBTLE_GRAY)
        tag_smash = _make_tag("SMASH", ACCENT_RED)
        tag_climax = _make_tag("CLIMAX", ACCENT_RED)

        total_real = ctrl.time_warp.real_duration  # 29.50s
        self.play(t_real.animate.set_value(0.5), FadeIn(tag_rally, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(1.8), run_time=1.3, rate_func=linear)
        self.play(t_real.animate.set_value(2.3), FadeOut(tag_rally), run_time=0.5, rate_func=linear)

        self.play(t_real.animate.set_value(12.5), run_time=10.2, rate_func=linear)

        self.play(t_real.animate.set_value(13.0), FadeIn(tag_smash, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(14.0), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(14.5), FadeOut(tag_smash), run_time=0.5, rate_func=linear)

        self.play(t_real.animate.set_value(17.7), run_time=3.2, rate_func=linear)

        self.play(t_real.animate.set_value(18.2), FadeIn(tag_climax, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(19.2), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(19.7), FadeOut(tag_climax), run_time=0.5, rate_func=linear)

        self.play(t_real.animate.set_value(total_real), run_time=total_real - 19.7, rate_func=linear)


class Test2_Ending(Scene):
    """Player B (Popov, far court) celebrates winning point + minimalist LIKE & FOLLOW outro."""
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs_test2()
        self.add(build_court())

        track_b = CausalTrack(rig_b, [
            TrackPoint(0.0, (0.0, 2.75), "standing",       -1.0, "smooth"),
            TrackPoint(0.8, (0.0, 2.75), "celebrate_rise", -1.0, "smooth"),
            TrackPoint(1.6, (0.0, 2.75), "celebrate_peak", -1.0, "decel"),
            TrackPoint(4.5, (0.0, 2.75), "celebrate_peak", -1.0, "smooth"),
        ])
        track_a = CausalTrack(rig_a, [
            TrackPoint(0.0, (0.76, -2.85), "standing", 1.0, "smooth"),
            TrackPoint(4.5, (0.65, -2.85), "standing", 1.0, "smooth"),
        ])

        t = ValueTracker(0.0)
        pB = always_redraw(lambda: track_b.build_at(t.get_value()))
        pA = always_redraw(lambda: track_a.build_at(t.get_value()))
        shuttle_settled = build_shuttlecock_v3(np.array([2.31, -3.05, 0.0]), np.array([0.2, -1.0, 0.0]), scale=1.22)
        self.add(pB, pA, shuttle_settled)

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
        self.play(t.animate.set_value(2.4), heart.animate.scale(1.22), run_time=0.4, rate_func=there_and_back)
        self.play(t.animate.set_value(4.5), run_time=2.5, rate_func=linear)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.0)
        self.wait(0.5)


class Test2_Thumbnail(Scene):
    """1080x1920 Vertical Cover: Far Player Jump Smash vs Near Red Player Full Dive!"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        rig_a, rig_b = make_rigs_test2()
        self.add(build_court())

        pos_b = np.array([-0.20, 1.85, 0.0])
        pos_a = np.array([0.95, -2.65, 0.0])

        pB = rig_b.build_mobject(pos_b, POSES_V3["smash_contact"], facing_x=1.0)
        pA = rig_a.build_mobject(pos_a, POSES_V3["dive_reach"], facing_x=1.0)

        contact_pt = pB.racket_head_center
        target_pt = np.array([1.75, -2.45, 0.0])

        slines = build_speed_lines(target_pt - contact_pt, (contact_pt + target_pt) * 0.5, opacity=0.85, color=ACCENT_RED, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.22, color=ACCENT_RED, max_radius=1.25, n_rays=12)
        trail = Line(contact_pt, contact_pt + (target_pt - contact_pt) * 0.42, color=ACCENT_RED, stroke_width=7.5, stroke_opacity=0.65)
        shuttle = build_shuttlecock_v3(
            contact_pt + (target_pt - contact_pt) * 0.44,
            target_pt - contact_pt,
            scale=1.65,
        )

        kicker_bg = RoundedRectangle(
            corner_radius=0.14, width=4.2, height=0.60,
            fill_color=ACCENT_RED, fill_opacity=1.0, stroke_width=0,
        ).move_to(np.array([0.0, 7.25, 0.0]))
        kicker = Text("UNREAL COMEBACK!", font=MONO_FONT, font_size=24, color=WHITE, weight=BOLD).move_to(kicker_bg)

        main_title = Text("STICKMAN", font=MONO_FONT, font_size=60, color=INK_BLACK, weight=BOLD).move_to(np.array([0.0, 6.32, 0.0]))
        sub_title = Text("BADMINTON", font=MONO_FONT, font_size=48, color=ACCENT_RED, weight=BOLD).next_to(main_title, DOWN, buff=0.10)

        self.add(pB, slines, trail, burst, pA, shuttle, kicker_bg, kicker, main_title, sub_title)


# ─────────────────────────────────────────────────────────────────────────────
# BUILD CLI
# ─────────────────────────────────────────────────────────────────────────────
def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def build_preview():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "540,960", "--fps", "30", "v3/match_test2.py", "Test2_Preview"])
    silent_mp4 = "media/videos/match_test2/960p30/Test2_Preview.mp4"

    ctrl, _ = build_test2_preview_controller()
    events = ctrl.audio_events_real(scene_real_offset=0.0)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = f"{OUT_DIR}/audio_preview.wav"
    render_audio_track(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/preview_v3.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4, "-loglevel", "error",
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
    scenes = ["Test2_Opening", "Test2_FullMatch", "Test2_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", "v3/match_test2.py", *scenes])

    concat_file = f"{OUT_DIR}/concat.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../media/videos/match_test2/1920p30/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_final.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    ctrl, _ = build_test2_full_controller()
    events = ctrl.audio_events_real(scene_real_offset=2.0)
    events.append((2.0 + ctrl.time_warp.real_duration + 0.25, "victory", 0.0))

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = f"{OUT_DIR}/audio_final.wav"
    render_audio_track(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v3.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4, "-loglevel", "error",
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
    _run([manim_bin, "-r", "1080,1920", "--format=png", "-s", "v3/match_test2.py", "Test2_Thumbnail"])
    _run(["cp", "media/images/match_test2/Test2_Thumbnail_ManimCE_v0.22.1.png", f"{OUT_DIR}/thumbnail_v3.png"])
    print(f"=== BUILT {OUT_DIR}/thumbnail_v3.png ===")


def build_test2_marathon_controller() -> tuple[MatchController, CameraController]:
    """
    FULL MARATHON RALLY recreating the ENTIRE 0.0s - 64.0s match in input/test2.mp4 (33 shots):
      - Part 1 (0.0s  - 22.0s): Opening clears, net exchanges, deep left/right lunges
      - Part 2 (22.0s - 43.0s): Tempo escalation, B's Smash Wave 1 (t=29.2s), B's low net save (t=38.8s)
      - Part 3 (43.0s - 63.0s): Climax — A's Jump Smash (t=48.8s), B's 7-phase Dive Save (t=54.2s),
                                B's Winning Jump Smash (t=58.2s) -> A's Miss Reach -> Floor Double Bounce 'IN'
    Real duration with 3 brief slow-mo highlights (+1.9s) = ~64.5s (+ 2.0s Opening + 5.5s Ending = ~72s total, matching 71.32s source!)
    """
    rig_a, rig_b = make_rigs_test2()
    shots = [
        # ── PART 1: OPENING & MID-COURT BATTLE (0.0s - 22.0s) ───────────────
        RallyShot(0.30,  "A", (-0.6, -2.8),  1.0, "clear",         apex_boost=1.80, drag=0.48),
        RallyShot(2.05,  "B", (0.4,   2.5), -1.0, "clear",         apex_boost=1.70, drag=0.48),
        RallyShot(3.75,  "A", (0.7,  -2.2),  1.0, "lunge_right",   apex_boost=1.35, drag=0.50),
        RallyShot(5.45,  "B", (1.2,   2.3),  1.0, "lunge_right",   apex_boost=1.55, drag=0.52),
        RallyShot(7.20,  "A", (-0.5, -2.6),  1.0, "defense_block", apex_boost=1.25, drag=0.48),
        RallyShot(8.90,  "B", (0.3,   1.8), -1.0, "lunge_right",   apex_boost=1.15, drag=0.46),
        RallyShot(10.65, "A", (-0.8, -2.1),  1.0, "lunge_left",    apex_boost=1.65, drag=0.50),
        RallyShot(12.45, "B", (-0.9,  2.6), -1.0, "clear",         apex_boost=1.85, drag=0.48),
        RallyShot(14.25, "A", (-1.3, -2.9),  1.0, "lunge_left",    apex_boost=1.60, drag=0.50),
        RallyShot(16.05, "B", (0.9,   2.5),  1.0, "clear",         apex_boost=1.75, drag=0.48),
        RallyShot(17.85, "A", (1.35, -2.7),  1.0, "lunge_right",   apex_boost=1.55, drag=0.50),
        RallyShot(19.65, "B", (-0.6,  2.5), -1.0, "clear",         apex_boost=1.85, drag=0.48),
        RallyShot(21.45, "A", (-1.45,-3.1),  1.0, "lunge_left",    apex_boost=1.85, drag=0.48),

        # ── PART 2: TEMPO ESCALATION & SMASH WAVE 1 (22.0s - 43.0s) ─────────
        RallyShot(23.30, "B", (0.5,   2.6), -1.0, "clear",         apex_boost=1.75, drag=0.48),
        RallyShot(25.10, "A", (-1.2, -2.5),  1.0, "lunge_left",    apex_boost=1.60, drag=0.50),
        RallyShot(26.90, "B", (0.9,   2.4),  1.0, "lunge_right",   apex_boost=1.85, drag=0.48),
        # Smash Wave 1 by B (Popov) at t=29.55 -> A defends low & saves!
        RallyShot(28.45, "A", (0.2,  -2.9),  1.0, "lunge_right",   apex_boost=1.90, drag=0.48),
        RallyShot(30.85, "B", (0.35,  2.7), -1.0, "smash",         apex_boost=0.35, drag=0.25),
        RallyShot(31.75, "A", (1.15, -2.6),  1.0, "defense_block", apex_boost=1.65, drag=0.50),
        RallyShot(33.75, "B", (-0.8,  2.5), -1.0, "clear",         apex_boost=1.70, drag=0.48),
        RallyShot(35.55, "A", (1.2,  -2.3),  1.0, "lunge_right",   apex_boost=1.15, drag=0.46),
        RallyShot(37.45, "B", (0.85,  1.6),  1.0, "lunge_right",   apex_boost=1.35, drag=0.48),
        RallyShot(39.35, "A", (-1.1, -2.6),  1.0, "lunge_left",    apex_boost=1.75, drag=0.50),
        RallyShot(41.20, "B", (-0.4,  2.6), -1.0, "clear",         apex_boost=1.85, drag=0.48),

        # ── PART 3: CLIMAX (47.0s - 63.8s in source) ────────────────────────
        RallyShot(43.05, "A", (1.30, -2.5),  1.0, "lunge_right",   apex_boost=1.50, drag=0.50),
        RallyShot(44.85, "B", (-0.65, 1.9), -1.0, "lunge_right",   apex_boost=1.30, drag=0.48),
        RallyShot(46.65, "A", (-1.20,-1.9),  1.0, "lunge_left",    apex_boost=1.85, drag=0.48),
        RallyShot(48.55, "B", (0.55,  2.7), -1.0, "clear",         apex_boost=1.95, drag=0.46),

        # Player A (Red, near) Jump Smash at t=51.15 -> Player B blocks!
        RallyShot(51.15, "A", (0.15, -3.3),  1.0, "smash",         apex_boost=0.35, drag=0.24),
        RallyShot(52.00, "B", (0.95,  2.4),  1.0, "defense_block", apex_boost=1.65, drag=0.50),

        # Player B (Black, far) 7-phase Dive Save to his left at t=56.45!
        RallyShot(54.25, "A", (-1.15,-2.1),  1.0, "lunge_left",    apex_boost=1.05, drag=0.45),
        RallyShot(56.45, "B", (-1.15, 1.55),-1.0, "dive_save",     apex_boost=2.15, drag=0.48),

        # Counter -> Player B (Popov) WINNING JUMP SMASH at t=60.45 -> A Miss Reach -> Floor IN!
        RallyShot(58.30, "A", (-0.95,-2.9),  1.0, "lunge_left",    apex_boost=1.95, drag=0.48),
        RallyShot(
            t_contact=60.45,
            hitter="B",
            hitter_pos=(0.25, 2.75),
            hitter_facing=-1.0,
            shot_type="smash",
            apex_boost=0.30,
            drag=0.22,
            t_floor_land=61.50,
            floor_pos=(1.85, -3.05),
            loser_miss_pos=(0.95, -2.85),
            loser_miss_facing=1.0,
        ),
    ]

    slow = [
        SlowMoWindow(30.65, 31.05, stretch_factor=2.0),   # +0.40s on Smash Wave 1
        SlowMoWindow(50.90, 51.40, stretch_factor=2.2),   # +0.60s on A's Jump Smash
        SlowMoWindow(56.20, 56.80, stretch_factor=2.333), # +0.80s on B's Dive Save
    ]
    # sim_duration = 64.50s + 1.80s slow-mo = 66.30s real (+ 2.0s Opening + 5.5s Ending = 73.8s!)
    ctrl = MatchController(
        rig_a, rig_b, shots, sim_duration=64.50, slow_windows=slow,
        initial_pos_a=(-0.4, -3.0), initial_pos_b=(0.3, 2.5),
    )

    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),
            CameraKeyframe(10.65, (-0.18,-0.15), 0.96),
            CameraKeyframe(17.85, (0.22, -0.20), 0.95),
            CameraKeyframe(25.10, (-0.20,-0.10), 0.95),
            CameraKeyframe(30.85, (0.15,  0.55), 0.85),  # Smash Wave 1 by B
            CameraKeyframe(33.50, (0.0,   0.0),  0.98),
            CameraKeyframe(43.05, (0.20, -0.20), 0.95),
            CameraKeyframe(51.15, (0.10, -0.55), 0.84),  # A's Jump Smash
            CameraKeyframe(52.50, (0.20,  0.25), 0.92),
            CameraKeyframe(56.45, (-0.50, 0.95), 0.82),  # B's 7-phase Dive Save
            CameraKeyframe(58.60, (0.0,   0.20), 0.94),
            CameraKeyframe(60.45, (0.15,  0.65), 0.84),  # Winning Jump Smash by B
            CameraKeyframe(61.65, (0.45, -0.85), 0.85),  # A's Miss Reach + Floor IN!
            CameraKeyframe(63.40, (0.0,   0.0),  1.00),
            CameraKeyframe(64.50, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=30.85, duration=0.26, amplitude=0.12),
            CameraShake(t_start=51.15, duration=0.28, amplitude=0.13),
            CameraShake(t_start=60.45, duration=0.34, amplitude=0.14),
        ],
    )
    return ctrl, cam


class Test2_MarathonMatch(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test2_marathon_controller()
        self.add(build_court())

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

        tag_rally = _make_tag("RALLY", SUBTLE_GRAY)
        tag_smash = _make_tag("SMASH", ACCENT_RED)
        tag_climax = _make_tag("CLIMAX", ACCENT_RED)

        total_real = ctrl.time_warp.real_duration  # 66.30s
        # Transient non-repeating labels at the 3 major narrative acts
        self.play(t_real.animate.set_value(0.5), FadeIn(tag_rally, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(1.8), run_time=1.3, rate_func=linear)
        self.play(t_real.animate.set_value(2.3), FadeOut(tag_rally), run_time=0.5, rate_func=linear)

        # Rally continues until Smash Wave 1 (~30.2s real)
        self.play(t_real.animate.set_value(30.0), run_time=27.7, rate_func=linear)
        self.play(t_real.animate.set_value(30.5), FadeIn(tag_smash, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(31.5), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(32.0), FadeOut(tag_smash), run_time=0.5, rate_func=linear)

        # Continues until Climax Dive Save & Comeback (~55.0s real)
        self.play(t_real.animate.set_value(55.2), run_time=23.2, rate_func=linear)
        self.play(t_real.animate.set_value(55.7), FadeIn(tag_climax, shift=DOWN * 0.1), run_time=0.5, rate_func=linear)
        self.play(t_real.animate.set_value(56.7), run_time=1.0, rate_func=linear)
        self.play(t_real.animate.set_value(57.2), FadeOut(tag_climax), run_time=0.5, rate_func=linear)

        # Dive recovery -> Winning Jump Smash -> Miss Reach -> Double Bounce IN
        self.play(t_real.animate.set_value(total_real), run_time=total_real - 57.2, rate_func=linear)


def build_full_marathon():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    scenes = ["Test2_Opening", "Test2_MarathonMatch", "Test2_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", "v3/match_test2.py", *scenes])

    concat_file = f"{OUT_DIR}/concat_full.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../media/videos/match_test2/1920p30/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_marathon.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    ctrl, _ = build_test2_marathon_controller()
    events = ctrl.audio_events_real(scene_real_offset=2.0)
    events.append((2.0 + ctrl.time_warp.real_duration + 0.25, "victory", 0.0))

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    wav = f"{OUT_DIR}/audio_full.wav"
    render_audio_track(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v3_full.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4, "-loglevel", "error",
    ])
    os.remove(silent_mp4)

    fps_sample = 24.0 / max(1.0, dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=red:box=1:boxcolor=white@0.85,tile=6x4",
        "-frames:v", "1", f"{OUT_DIR}/final_full_review.jpg", "-loglevel", "error",
    ])

    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "preview":
        build_preview()
    elif mode == "final":
        build_final()
    elif mode == "full":
        build_full_marathon()
    elif mode == "thumb":
        build_thumb()
    elif mode == "all":
        build_preview()
        build_final()
        build_full_marathon()
        build_thumb()
    else:
        raise ValueError(f"Unknown mode: {mode}")

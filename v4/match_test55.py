"""
v4/match_test55.py — Stickman Badminton V4 Production for input/test55.mp4.

Real Match: Men's Doubles (2v2) — HSBC BWF World Tour (Denmark Open)
  - Team A (Near, Royal Blue #2563EB): Indonesian pair (Point Winners!)
  - Team B (Far,  Crimson Red #E63946): Opponents in red/brown jerseys
  - StoryFormat: epic_smash ("WHAT A SMASH!" / "UNSTOPPABLE!" / "HOW DID HE GET THAT?" / "RATE THIS SHOT!")
  - Climax: Blue back-right Jump Smash -> Red wide-left 7-phase Dive Save ->
            Blue deep back-left Winning Jump Smash -> Red miss_reach -> Far-court floor IN double-bounce!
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
from v3 import ACCENT_RED, BG_COLOR, INK_BLACK, MONO_FONT
from v3.audio_engine import AudioEvent, StylizedBadmintonAudio
from v3.doubles_controller import DoublesMatchController, DoublesShot
from v3.match_controller import CausalTrack, SlowMoWindow, TrackPoint
from v3.objects import build_court, build_impact_burst, build_shuttlecock_v3, build_speed_lines
from v3.rig import POSES_V3
from v4.story_engine import FORMATS, TEAM_BLUE, TEAM_RED, make_pill_overlay, make_v4_rigs

config.frame_width = 9.0
config.frame_height = 16.0

OUT_DIR = "output/test55"
FMT = FORMATS["epic_smash"]


def build_test55_controller() -> tuple[DoublesMatchController, CameraController]:
    """
    Faithful 26.80s real main rally mapped from input/test55.mp4 (35s live rally):
      - Setup (0.0 - 3.5s)      : Wide Shot, opening net push -> wide right defensive lift
      - Build-up (3.5 - 12.5s)  : Medium Shot, fast 2v2 flat drives & full-court clears
      - Climax 1 (12.5 - 16.5s) : Blue A2 Jump Smash ('UNSTOPPABLE!') -> Red block -> tight net drop
      - Climax 2 (16.5 - 19.0s) : Red B1 wide-left 7-phase Dive Save ('HOW DID HE GET THAT?')
      - Climax 3 & Payoff       : Blue A1 deep back-left Winning Jump Smash -> Red B2 miss_reach -> Far floor IN!
    """
    rigs = make_v4_rigs()
    shots = [
        # ── SETUP (Wide Shot: 0.0 - 3.5s — Opening net exchange & wide lift) ────
        DoublesShot(0.25,  "A1", (-0.55, -1.05),  1.0, "lunge_left",    apex_boost=0.50, drag=0.42),  # Tight net push
        DoublesShot(1.45,  "B2", (1.45,   1.35), -1.0, "lunge_right",   apex_boost=0.65, drag=0.38),  # Flat return drive
        DoublesShot(2.65,  "A2", (2.10,  -2.90),  1.0, "lunge_right",   apex_boost=2.65, drag=0.52),  # Wide right high lift

        # ── BUILD-UP (Medium Shot: 3.5 - 12.5s — Relentless 2v2 rotation & drives)
        DoublesShot(4.15,  "B2", (1.55,   4.10), -1.0, "clear",         apex_boost=0.55, drag=0.44),  # Deep drop to net
        DoublesShot(5.35,  "A1", (-1.65, -1.10),  1.0, "lunge_left",    apex_boost=0.48, drag=0.42),  # Tight net block
        DoublesShot(6.55,  "B1", (-1.55,  1.30), -1.0, "lunge_left",    apex_boost=0.68, drag=0.38),  # Cross-court flat drive
        DoublesShot(7.75,  "A2", (1.95,  -3.50),  1.0, "lunge_right",   apex_boost=0.64, drag=0.36),  # Flat counter-drive
        DoublesShot(8.95,  "B2", (1.60,   1.45), -1.0, "lunge_right",   apex_boost=0.70, drag=0.38),  # Fast drive to back-left
        DoublesShot(10.15, "A1", (-2.15, -4.45),  1.0, "clear",         apex_boost=2.75, drag=0.52),  # Deep back-left clear
        DoublesShot(11.70, "B1", (-1.50,  4.15), -1.0, "clear",         apex_boost=2.85, drag=0.50),  # High lift setting up smash!

        # ── CLIMAX 1: BLUE BACK-RIGHT JUMP SMASH ('UNSTOPPABLE!') ───────────────
        DoublesShot(13.55, "A2", (0.85,  -4.55),  1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(-0.55, -0.95)),
        DoublesShot(14.35, "B2", (1.55,   2.70),  1.0, "defense_block", apex_boost=0.62, drag=0.44),  # Low defensive block
        DoublesShot(15.55, "A1", (-0.60, -0.90),  1.0, "lunge_left",    apex_boost=0.46, drag=0.40),  # Razor-tight net drop!

        # ── CLIMAX 2: RED WIDE-LEFT 7-PHASE DIVE SAVE ('HOW DID HE GET THAT?') ──
        DoublesShot(17.35, "B1", (-1.70,  1.25), -1.0, "dive_save",     apex_boost=2.60, drag=0.50),  # Desperate high lift!

        # ── CLIMAX 3 & PAYOFF: BLUE DEEP BACK-LEFT WINNING JUMP SMASH -> FAR IN! ─
        DoublesShot(19.15, "A2", (1.45,  -4.35),  1.0, "clear",         apex_boost=0.52, drag=0.42),  # Attacking drop
        DoublesShot(20.25, "B2", (1.40,   1.55), -1.0, "lunge_right",   apex_boost=2.85, drag=0.50),  # High defensive lift
        DoublesShot(
            t_contact=21.95,
            hitter="A1",
            hitter_pos=(-1.05, -4.60),
            hitter_facing=1.0,
            shot_type="smash",
            apex_boost=0.08,
            drag=0.20,
            partner_pos=(0.55, -0.95),
            t_floor_land=22.90,
            floor_pos=(1.65, 3.35),
            loser_diver="B2",
            loser_miss_pos=(1.05, 2.95),
            loser_miss_facing=1.0,
        ),
    ]

    slow = [
        SlowMoWindow(13.35, 13.75, stretch_factor=2.0),  # +0.40s on Blue Jump Smash 1
        SlowMoWindow(17.10, 17.65, stretch_factor=2.2),  # +0.66s on Red Dive Save
        SlowMoWindow(21.75, 22.15, stretch_factor=2.0),  # +0.40s on Blue Winning Smash
    ]
    # sim_duration = 25.34s + 1.46s slow-mo = 26.80s real (+ 2.2s Hook + 4.0s Ending = 33.0s!)
    ctrl = DoublesMatchController(rigs, shots, sim_duration=25.34, slow_windows=slow)

    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),  # Wide Shot (Setup)
            CameraKeyframe(3.40,  (0.0,   0.0),  1.00),
            CameraKeyframe(6.50,  (0.05, -0.05), 0.92),  # Medium Shot (Build-up drives)
            CameraKeyframe(11.70, (0.0,   0.0),  0.96),
            CameraKeyframe(13.55, (0.20, -0.55), 0.83),  # Action Close-up: Blue Smash 1
            CameraKeyframe(15.00, (0.0,   0.15), 0.92),
            CameraKeyframe(17.35, (-0.45, 0.85), 0.82),  # Action Close-up: Red Dive Save
            CameraKeyframe(19.30, (0.0,   0.05), 0.94),
            CameraKeyframe(21.95, (-0.25,-0.55), 0.83),  # Action Close-up: Blue Winning Smash
            CameraKeyframe(23.05, (0.35,  0.85), 0.84),  # Payoff: Far-Court Floor IN + B2 Miss Reach
            CameraKeyframe(24.45, (0.0,   0.0),  1.00),
            CameraKeyframe(25.34, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=13.55, duration=0.25, amplitude=0.12),
            CameraShake(t_start=21.95, duration=0.34, amplitude=0.15),
        ],
    )
    return ctrl, cam


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 1: FRAME-0 ACTION HOOK (0.0s – 2.2s, ZERO BLANK FRAMES!)
# Flash-forward teaser of Blue's back-right Jump Smash (no ending spoiler!)
# ─────────────────────────────────────────────────────────────────────────────
class Test55_Hook(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, _ = build_test55_controller()
        self.add(build_court())

        # Start IMMEDIATELY at sim t=12.80 -> 14.00 (Blue A2 Jump -> Rotate -> Smash Contact!)
        t_sim = ValueTracker(12.80)
        self.camera.frame.set_width(9.0 * 0.84).move_to(np.array([0.20, -0.25, 0.0]))

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_pill_overlay(FMT.hook_text, bg_color=TEAM_BLUE, y_pos=5.55)

        self.add(players, sh, hook_pill)

        self.play(
            t_sim.animate.set_value(13.68),
            self.camera.frame.animate.set_width(9.0 * 0.81).move_to(np.array([0.24, -0.32, 0.0])),
            run_time=1.80,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.play(
            t_sim.animate.set_value(14.00),
            FadeOut(hook_pill),
            self.camera.frame.animate.set_width(9.0).move_to(ORIGIN),
            run_time=0.40,
            rate_func=linear,
        )


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 2: MAIN STORY (2.2s – 29.0s, 26.8s real)
# ─────────────────────────────────────────────────────────────────────────────
class Test55_MainStory(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test55_controller()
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

        pill_smash = make_pill_overlay(FMT.smash_text, bg_color=TEAM_BLUE, y_pos=5.35)
        pill_save = make_pill_overlay(FMT.save_text, bg_color=TEAM_RED, y_pos=6.45)

        total_real = ctrl.time_warp.real_duration  # 26.80s
        # 0.0 -> 13.20s: Uninterrupted Setup + Build-up rally
        self.play(t_real.animate.set_value(13.20), run_time=13.20, rate_func=linear)

        # 13.20 -> 14.90s: Blue Jump Smash 1 overlay ('UNSTOPPABLE!')
        self.play(t_real.animate.set_value(13.55), FadeIn(pill_smash, scale=0.85), run_time=0.35, rate_func=linear)
        self.play(t_real.animate.set_value(14.55), run_time=1.00, rate_func=linear)
        self.play(t_real.animate.set_value(14.90), FadeOut(pill_smash), run_time=0.35, rate_func=linear)

        # 14.90 -> 17.30s: Setup for Red Dive Save
        self.play(t_real.animate.set_value(17.30), run_time=2.40, rate_func=linear)

        # 17.30 -> 19.05s: Red 7-phase Dive Save overlay ('HOW DID HE GET THAT?')
        self.play(t_real.animate.set_value(17.65), FadeIn(pill_save, scale=0.85), run_time=0.35, rate_func=linear)
        self.play(t_real.animate.set_value(18.70), run_time=1.05, rate_func=linear)
        self.play(t_real.animate.set_value(19.05), FadeOut(pill_save), run_time=0.35, rate_func=linear)

        # 19.05 -> 26.80s: Blue Deep Back-Left Winning Jump Smash -> Red Miss -> Far Floor Double Bounce 'IN'
        self.play(t_real.animate.set_value(total_real), run_time=total_real - 19.05, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 3: SNAPPY ENDING & ENGAGEMENT CTA (29.0s – 33.0s, 4.0s real)
# Team Blue (A1 & A2) Celebrate Victory!
# ─────────────────────────────────────────────────────────────────────────────
class Test55_Ending(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_v4_rigs()
        self.add(build_court())

        tr_a1 = CausalTrack(rigs["A1"], [
            TrackPoint(0.0, (-0.85, -3.50), "standing",       1.0, "smooth"),
            TrackPoint(0.7, (-0.75, -3.40), "celebrate_rise", 1.0, "smooth"),
            TrackPoint(1.4, (-0.75, -3.40), "celebrate_peak", 1.0, "decel"),
            TrackPoint(3.4, (-0.75, -3.40), "celebrate_peak", 1.0, "smooth"),
        ])
        tr_a2 = CausalTrack(rigs["A2"], [
            TrackPoint(0.0, (0.75, -2.10), "standing",       -1.0, "smooth"),
            TrackPoint(0.8, (0.65, -2.20), "celebrate_rise", -1.0, "smooth"),
            TrackPoint(1.5, (0.65, -2.20), "celebrate_peak", -1.0, "decel"),
            TrackPoint(3.4, (0.65, -2.20), "celebrate_peak", -1.0, "smooth"),
        ])
        tr_b1 = CausalTrack(rigs["B1"], [
            TrackPoint(0.0, (-1.15, 2.55), "standing", -1.0, "smooth"),
            TrackPoint(3.4, (-1.05, 2.55), "standing", -1.0, "smooth"),
        ])
        tr_b2 = CausalTrack(rigs["B2"], [
            TrackPoint(0.0, (1.15, 3.05), "standing", 1.0, "smooth"),
            TrackPoint(3.4, (1.10, 2.95), "standing", 1.0, "smooth"),
        ])

        t = ValueTracker(0.0)
        p_grp = always_redraw(lambda: VGroup(
            tr_b2.build_at(t.get_value()),
            tr_b1.build_at(t.get_value()),
            tr_a2.build_at(t.get_value()),
            tr_a1.build_at(t.get_value()),
        ))
        shuttle_settled = build_shuttlecock_v3(np.array([1.75, 3.35, 0.0]), np.array([0.4, 0.9, 0.0]), scale=1.18)
        self.add(p_grp, shuttle_settled)

        cta_pill = make_pill_overlay(FMT.cta_text, bg_color=INK_BLACK, text_color=WHITE, y_pos=6.55)
        heart = VGroup(
            Circle(radius=0.12, color=TEAM_RED, fill_color=TEAM_RED, fill_opacity=1.0).move_to(np.array([-0.095, 0.07, 0.0])),
            Circle(radius=0.12, color=TEAM_RED, fill_color=TEAM_RED, fill_opacity=1.0).move_to(np.array([0.095, 0.07, 0.0])),
            Polygon(
                np.array([-0.21, 0.03, 0.0]), np.array([0.21, 0.03, 0.0]), np.array([0.0, -0.21, 0.0]),
                color=TEAM_RED, fill_color=TEAM_RED, fill_opacity=1.0, stroke_width=1.0,
            ),
        )
        like_sub = Text("LIKE & FOLLOW", font=MONO_FONT, font_size=22, color=TEAM_RED, weight=BOLD)
        like_row = VGroup(heart, like_sub).arrange(RIGHT, buff=0.20).next_to(cta_pill, DOWN, buff=0.24)

        self.play(
            t.animate.set_value(1.4),
            FadeIn(cta_pill, shift=DOWN * 0.12),
            FadeIn(like_row, shift=UP * 0.10),
            run_time=1.2,
        )
        self.play(t.animate.set_value(2.0), heart.animate.scale(1.22), run_time=0.4, rate_func=there_and_back)
        self.play(t.animate.set_value(3.4), run_time=1.6, rate_func=linear)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ─────────────────────────────────────────────────────────────────────────────
# PREVIEW SCENE (10.5s: Frame-0 Hook + Smash + Dive Save + Winning Smash!)
# ─────────────────────────────────────────────────────────────────────────────
class Test55_Preview(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_test55_controller()
        self.add(build_court())

        # Segment A (0.0 -> 2.0s): Instant Frame-0 Hook!
        t_sim = ValueTracker(12.80)
        self.camera.frame.set_width(9.0 * 0.84).move_to(np.array([0.22, -0.50, 0.0]))
        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_pill_overlay(FMT.hook_text, bg_color=TEAM_BLUE, y_pos=5.85)
        self.add(players, sh, hook_pill)

        self.play(t_sim.animate.set_value(13.68), run_time=1.65, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeOut(hook_pill), self.camera.frame.animate.set_width(9.0).move_to(ORIGIN), run_time=0.35)

        # Segment B (2.0 -> 10.5s): Jump straight into Climax (Blue Smash -> Red Dive Save -> Winning Smash!)
        t_sim.set_value(15.2)
        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim.get_value())
            frame.set_width(width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)
        self.play(t_sim.animate.set_value(23.7), run_time=8.5, rate_func=linear)


class Test55_Thumbnail(Scene):
    """1080x1920 High-CTR Vertical V4 Cover — Blue Winning Jump Smash vs Red Dive!"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_v4_rigs()
        self.add(build_court())

        pB1 = rigs["B1"].build_mobject(np.array([-1.35, 1.85, 0.0]), POSES_V3["defense_low"],   facing_x=-1.0)
        pB2 = rigs["B2"].build_mobject(np.array([1.05,  2.55, 0.0]), POSES_V3["dive_reach"],    facing_x=1.0)
        pA2 = rigs["A2"].build_mobject(np.array([1.65, -2.15, 0.0]), POSES_V3["ready"],         facing_x=-1.0)
        pA1 = rigs["A1"].build_mobject(np.array([-0.85,-3.65, 0.0]), POSES_V3["smash_contact"], facing_x=1.0)

        contact_pt = pA1.racket_head_center
        target_pt = np.array([1.55, 2.75, 0.0])

        slines = build_speed_lines(target_pt - contact_pt, (contact_pt + target_pt) * 0.5, opacity=0.82, color=TEAM_BLUE, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.22, color=TEAM_BLUE, max_radius=1.22, n_rays=12)
        trail = Line(contact_pt, contact_pt + (target_pt - contact_pt) * 0.44, color=TEAM_BLUE, stroke_width=7.2, stroke_opacity=0.68)
        shuttle = build_shuttlecock_v3(contact_pt + (target_pt - contact_pt) * 0.46, target_pt - contact_pt, scale=1.62)

        kicker_bg = RoundedRectangle(
            corner_radius=0.14, width=5.4, height=0.62,
            fill_color=TEAM_BLUE, fill_opacity=1.0, stroke_width=0,
        ).move_to(np.array([0.0, 7.25, 0.0]))
        kicker = Text(FMT.thumb_kicker, font=MONO_FONT, font_size=24, color=WHITE, weight=BOLD).move_to(kicker_bg)

        main_title = Text("STICKMAN", font=MONO_FONT, font_size=60, color=INK_BLACK, weight=BOLD).move_to(np.array([0.0, 6.32, 0.0]))
        sub_title = Text("BADMINTON", font=MONO_FONT, font_size=48, color=TEAM_RED, weight=BOLD).next_to(main_title, DOWN, buff=0.10)

        self.add(pB2, pB1, slines, trail, burst, pA2, pA1, shuttle, kicker_bg, kicker, main_title, sub_title)


# ─────────────────────────────────────────────────────────────────────────────
# BUILD DRIVER
# ─────────────────────────────────────────────────────────────────────────────
def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def _hook_audio_events() -> list[AudioEvent]:
    """Exact stylized audio for the 2.2s Hook teaser (Blue Jump -> Smash Contact -> Crowd Ooh)."""
    return [
        AudioEvent(0.25, "PLAYER_JUMP", 0.25),
        AudioEvent(1.45, "SMASH", 0.25, shot_type="smash"),
        AudioEvent(1.62, "CROWD_OOH", 0.0),
    ]


def build_preview():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "540,960", "--fps", "30", "v4/match_test55.py", "Test55_Preview"])
    silent_mp4 = "media/videos/match_test55/960p30/Test55_Preview.mp4"

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    ctrl, _ = build_test55_controller()
    events = _hook_audio_events()
    for s in ctrl.shots:
        if 15.2 <= s.t_contact <= 23.7:
            t_r = 2.0 + (s.t_contact - 15.2)
            pan = max(-0.55, min(0.55, s.hitter_pos[0] / 3.5))
            if s.shot_type == "smash":
                events.append(AudioEvent(t_r, "SMASH", pan, shot_type="smash"))
                events.append(AudioEvent(t_r + 0.16, "CROWD_OOH", 0.0))
            elif s.shot_type == "dive_save":
                events.append(AudioEvent(t_r, "SHUTTLECOCK_CONTACT", pan, shot_type="dive_save"))
                events.append(AudioEvent(t_r + 0.16, "CROWD_OOH", 0.0))
            else:
                events.append(AudioEvent(t_r, "SHUTTLECOCK_CONTACT", pan, shot_type="drive"))

    wav = f"{OUT_DIR}/audio_preview_v4.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/preview_v4.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=1.5dB,alimiter=limit=0.78:attack=1:release=30:level=disabled",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    fps_sample = 16.0 / max(1.0, dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=270:480,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=22:fontcolor=red:box=1:boxcolor=white@0.85,tile=4x4",
        "-frames:v", "1", f"{OUT_DIR}/preview_v4_review.jpg", "-loglevel", "error",
    ])
    print(f"=== BUILT {out_mp4} ({dur:.2f}s) ===")


def build_final():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    scenes = ["Test55_Hook", "Test55_MainStory", "Test55_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", "v4/match_test55.py", *scenes])

    concat_file = f"{OUT_DIR}/concat_v4.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../media/videos/match_test55/1920p30/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_v4.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    hook_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", "media/videos/match_test55/1920p30/Test55_Hook.mp4"],
        text=True,
    ).strip())
    total_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())

    ctrl, _ = build_test55_controller()
    events = _hook_audio_events() + ctrl.extract_stylized_audio_events(scene_real_offset=hook_dur)

    wav = f"{OUT_DIR}/audio_final_v4.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, total_dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v4.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=1.5dB,alimiter=limit=0.78:attack=1:release=30:level=disabled",
        "-c:a", "aac", "-b:a", "192k", "-shortest", out_mp4, "-loglevel", "error",
    ])
    os.remove(silent_mp4)

    fps_sample = 24.0 / max(1.0, total_dur)
    _run([
        "ffmpeg", "-y", "-i", out_mp4,
        "-vf", f"fps={fps_sample:.4f},scale=216:384,drawtext=text='%{{pts\\:flt}}s':x=8:y=8:fontsize=20:fontcolor=red:box=1:boxcolor=white@0.85,tile=6x4",
        "-frames:v", "1", f"{OUT_DIR}/final_v4_review.jpg", "-loglevel", "error",
    ])

    info = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size", "-of", "default=noprint_wrappers=1", out_mp4],
        text=True,
    )
    print(f"\n=== BUILT {out_mp4} ===\n{info}")


def build_thumb():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "1080,1920", "--format=png", "-s", "v4/match_test55.py", "Test55_Thumbnail"])
    _run(["cp", "media/images/match_test55/Test55_Thumbnail_ManimCE_v0.22.1.png", f"{OUT_DIR}/thumbnail_v4.png"])
    print(f"=== BUILT {OUT_DIR}/thumbnail_v4.png ===")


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

"""
v4/story_engine.py — Short-Form Storytelling & Retention Engine (TikTok / Shorts / Reels).

Reuses 100% of V3 DoublesMatchController, StickmanRigV3, ShuttlePhysics, CameraController,
and 4-layer StylizedBadmintonAudio, adding:
  1. Pluggable StoryFormat system (impossible_saves, epic_smash, crazy_rally)
  2. Frame-0 Action Hook (ZERO white frames, ZERO static title delay)
  3. High-contrast 2-team minimalist color identity (Team Blue vs Team Red)
  4. 3-shot storytelling camera (Wide -> Medium -> Action Close-up)
  5. Punchy safe-area emotion overlays & engagement CTA ending
"""

from dataclasses import dataclass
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
from v3.audio_engine import AudioEvent, StylizedBadmintonAudio
from v3.doubles_controller import DoublesMatchController, DoublesShot
from v3.match_controller import CausalTrack, SlowMoWindow, TrackPoint
from v3.objects import build_court, build_impact_burst, build_shuttlecock_v3, build_speed_lines
from v3.rig import POSES_V3, StickmanRigV3

config.frame_width = 9.0
config.frame_height = 16.0

TEAM_BLUE = "#2563EB"  # Team A (Near) crisp royal blue accent
TEAM_RED = ACCENT_RED  # Team B (Far) crimson red accent
OUT_DIR = "output/v4"


@dataclass(frozen=True)
class StoryFormat:
    name: str
    hook_text: str
    smash_text: str
    save_text: str
    cta_text: str
    thumb_kicker: str


FORMATS = {
    "impossible_saves": StoryFormat(
        name="impossible_saves",
        hook_text="NO WAY HE SAVED THAT!",
        smash_text="WHAT A SMASH!",
        save_text="STILL ALIVE!",
        cta_text="WOULD YOU SAVE THIS?",
        thumb_kicker="NO WAY HE SAVED THAT!",
    ),
    "epic_smash": StoryFormat(
        name="epic_smash",
        hook_text="WHAT A SMASH!",
        smash_text="UNSTOPPABLE!",
        save_text="HOW DID HE GET THAT?",
        cta_text="RATE THIS SHOT!",
        thumb_kicker="WHAT A SMASH!",
    ),
    "crazy_rally": StoryFormat(
        name="crazy_rally",
        hook_text="THIS RALLY NEVER ENDS!",
        smash_text="HUGE SMASH!",
        save_text="STILL ALIVE!",
        cta_text="WHO WON THIS POINT?",
        thumb_kicker="CRAZY 2V2 RALLY!",
    ),
}

ACTIVE_FORMAT = FORMATS["impossible_saves"]


def make_v4_rigs() -> dict[str, StickmanRigV3]:
    """High-contrast 2-team minimalist identity: Team A = Blue, Team B = Red."""
    return {
        "A1": StickmanRigV3(scale=0.98, accent_color=TEAM_BLUE, stroke_w=5.2),
        "A2": StickmanRigV3(scale=0.98, accent_color=TEAM_BLUE, stroke_w=5.2),
        "B1": StickmanRigV3(scale=0.78, accent_color=TEAM_RED,  stroke_w=5.0),
        "B2": StickmanRigV3(scale=0.78, accent_color=TEAM_RED,  stroke_w=5.0),
    }


def make_pill_overlay(text: str, bg_color: str = ACCENT_RED, text_color=WHITE, y_pos: float = 6.35) -> VGroup:
    """High-contrast, TikTok/Shorts safe-area text overlay (never overlaps court/players)."""
    t = Text(text, font=MONO_FONT, font_size=26, color=text_color, weight=BOLD)
    pad_w = min(8.0, t.width + 0.75)
    bg = RoundedRectangle(
        corner_radius=0.14, width=pad_w, height=0.64,
        fill_color=bg_color, fill_opacity=0.96, stroke_width=0,
    )
    grp = VGroup(bg, t).move_to(np.array([0.0, y_pos, 0.0]))
    return grp


# ─────────────────────────────────────────────────────────────────────────────
# STORY TIMELINES (33s Full V4 & 10.5s Preview V4)
# ─────────────────────────────────────────────────────────────────────────────
def build_v4_main_controller() -> tuple[DoublesMatchController, CameraController]:
    """
    Tight 26.8s real main rally (after 2.2s Hook, before 4.0s Ending -> 33.0s total!):
      - Setup (0.0 - 3.0s)          : Wide Shot, 4 players in active 2v2 rally
      - Build-up (3.0 - 11.5s)      : Fast flat drives & front-back/side-by-side rotation
      - Climax (11.5 - 21.5s)       : Blue Jump Smash ('WHAT A SMASH!') -> Red 7-phase Dive Save
                                      ('STILL ALIVE!') -> Red Comeback Winning Jump Smash!
      - Payoff (21.5 - 25.4s)       : Blue dives & misses -> Shuttle slams IN & double-bounces!
    """
    rigs = make_v4_rigs()
    shots = [
        # ── SETUP (Wide Shot: 0.0 - 3.0s — High baseline clear -> tight net drop!) ─
        DoublesShot(0.25,  "A1", (-0.65, -4.65),  1.0, "clear",         apex_boost=2.75, drag=0.52),  # High clear
        DoublesShot(1.65,  "B2", (1.60,   3.95), -1.0, "clear",         apex_boost=0.55, drag=0.45),  # Tight drop to net
        DoublesShot(2.85,  "A2", (0.75,  -0.95),  1.0, "lunge_right",   apex_boost=0.48, drag=0.42),  # Net drop skimming tape!

        # ── BUILD-UP (Medium Shot: 3.0 - 11.5s — Flat drives & high clears!) ──────
        DoublesShot(4.05,  "B1", (-1.55,  1.25), -1.0, "lunge_left",    apex_boost=0.68, drag=0.38),  # Flat drive
        DoublesShot(5.25,  "A1", (-2.05, -3.20),  1.0, "lunge_left",    apex_boost=0.62, drag=0.36),  # Flat counter-drive
        DoublesShot(6.40,  "B2", (1.50,   1.45),  1.0, "lunge_right",   apex_boost=0.52, drag=0.42),  # Soft net drop
        DoublesShot(7.60,  "A2", (1.85,  -1.15),  1.0, "lunge_right",   apex_boost=2.65, drag=0.52),  # High defensive lift
        DoublesShot(9.05,  "B1", (-1.45,  4.10), -1.0, "clear",         apex_boost=2.70, drag=0.52),  # Deep high clear
        DoublesShot(10.60, "A1", (-0.85, -4.75),  1.0, "clear",         apex_boost=2.60, drag=0.52),  # Deep high clear
        DoublesShot(12.05, "B2", (1.45,   4.15), -1.0, "clear",         apex_boost=2.85, drag=0.50),  # High loft setting up smash!

        # ── CLIMAX 1: BLUE DEEP BACK-COURT JUMP SMASH ('WHAT A SMASH!') ───────────
        DoublesShot(13.85, "A2", (0.55,  -4.65),  1.0, "smash",         apex_boost=0.10, drag=0.22, partner_pos=(-0.55, -0.95)),
        DoublesShot(14.65, "B2", (1.65,   2.85),  1.0, "defense_block", apex_boost=0.65, drag=0.44),  # Low defensive block
        DoublesShot(15.85, "A1", (-0.65, -0.85),  1.0, "lunge_left",    apex_boost=0.46, drag=0.40),  # Razor-tight net drop!

        # ── CLIMAX 2: RED WIDE-NET 7-PHASE DIVE SAVE ('STILL ALIVE!') ─────────────
        DoublesShot(17.65, "B1", (-1.75,  1.20), -1.0, "dive_save",     apex_boost=2.55, drag=0.50),  # High desperation lift!

        # ── CLIMAX 3 & PAYOFF: RED DEEP BASELINE WINNING SMASH -> CORNER IN! ──────
        DoublesShot(19.45, "A2", (1.80,  -3.85),  1.0, "lunge_right",   apex_boost=2.65, drag=0.50),  # High clear to B2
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
        SlowMoWindow(13.65, 14.05, stretch_factor=2.0),  # +0.40s on Blue Jump Smash
        SlowMoWindow(17.40, 17.95, stretch_factor=2.2),  # +0.66s on Red Dive Save
        SlowMoWindow(21.45, 21.85, stretch_factor=2.0),  # +0.40s on Red Winning Smash
    ]
    # sim_duration = 25.34s + 1.46s slow-mo = 26.80s real (+ 2.2s Hook + 4.0s Ending = 33.0s!)
    ctrl = DoublesMatchController(rigs, shots, sim_duration=25.34, slow_windows=slow)

    # 3-Shot Storytelling Camera Plan: Wide (1.0) -> Medium (0.92) -> Action Close-up (0.82)
    cam = CameraController(
        keyframes=[
            CameraKeyframe(0.00,  (0.0,   0.0),  1.00),  # Wide Shot (Setup)
            CameraKeyframe(3.20,  (0.0,   0.0),  1.00),
            CameraKeyframe(6.40,  (0.05, -0.05), 0.92),  # Medium Shot (Build-up drives)
            CameraKeyframe(12.00, (0.0,   0.0),  0.96),
            CameraKeyframe(13.85, (0.10, -0.45), 0.83),  # Action Close-up: Blue Smash
            CameraKeyframe(15.20, (0.0,   0.15), 0.92),
            CameraKeyframe(17.65, (-0.45, 0.85), 0.82),  # Action Close-up: Red Dive Save
            CameraKeyframe(19.60, (0.0,   0.15), 0.94),
            CameraKeyframe(21.65, (0.15,  0.60), 0.83),  # Action Close-up: Winning Smash
            CameraKeyframe(22.80, (-0.40,-0.75), 0.84),  # Payoff: Floor IN + Miss Reach
            CameraKeyframe(24.40, (0.0,   0.0),  1.00),
            CameraKeyframe(25.34, (0.0,   0.0),  1.00),
        ],
        shakes=[
            CameraShake(t_start=13.85, duration=0.25, amplitude=0.12),
            CameraShake(t_start=21.65, duration=0.32, amplitude=0.14),
        ],
    )
    return ctrl, cam


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 1: FRAME-0 ACTION HOOK (0.0s – 2.2s, ZERO BLANK FRAMES!)
# Flash-forward teaser of the Impossible Dive Save (no ending spoiler!)
# ─────────────────────────────────────────────────────────────────────────────
class V4_Hook(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, _ = build_v4_main_controller()
        self.add(build_court())

        # Start IMMEDIATELY at sim t=16.55 -> 18.05 (Dive Launch -> Reach -> Contact!)
        t_sim = ValueTracker(16.55)
        self.camera.frame.set_width(9.0 * 0.84).move_to(np.array([-0.42, 0.80, 0.0]))

        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_pill_overlay(ACTIVE_FORMAT.hook_text, bg_color=TEAM_RED, y_pos=5.85)

        # Frame 0 ALREADY has all 4 players in mid-dive action + bold hook text!
        self.add(players, sh, hook_pill)

        # Fast launch into slow-mo contact teaser (1.8s), then crisp zoom-out whip into rally (0.4s)
        self.play(
            t_sim.animate.set_value(17.75),
            self.camera.frame.animate.set_width(9.0 * 0.81).move_to(np.array([-0.48, 0.88, 0.0])),
            run_time=1.80,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.play(
            t_sim.animate.set_value(18.05),
            FadeOut(hook_pill),
            self.camera.frame.animate.set_width(9.0).move_to(ORIGIN),
            run_time=0.40,
            rate_func=linear,
        )


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 2: MAIN STORY (2.2s – 29.0s, 26.8s real)
# Setup -> Build-up -> Climax (Smash + Dive Save + Comeback) -> Payoff (IN!)
# ─────────────────────────────────────────────────────────────────────────────
class V4_MainStory(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_v4_main_controller()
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

        pill_smash = make_pill_overlay(ACTIVE_FORMAT.smash_text, bg_color=TEAM_BLUE, y_pos=6.25)
        pill_save = make_pill_overlay(ACTIVE_FORMAT.save_text, bg_color=TEAM_RED, y_pos=6.25)

        total_real = ctrl.time_warp.real_duration  # 26.80s
        # 0.0 -> 13.5s: Pure uninterrupted Setup + Build-up rally!
        self.play(t_real.animate.set_value(13.50), run_time=13.50, rate_func=linear)

        # 13.5 -> 15.1s: Blue Jump Smash overlay ('WHAT A SMASH!')
        self.play(t_real.animate.set_value(13.85), FadeIn(pill_smash, scale=0.85), run_time=0.35, rate_func=linear)
        self.play(t_real.animate.set_value(14.85), run_time=1.00, rate_func=linear)
        self.play(t_real.animate.set_value(15.20), FadeOut(pill_smash), run_time=0.35, rate_func=linear)

        # 15.2 -> 17.6s: Setup for Dive Save
        self.play(t_real.animate.set_value(17.60), run_time=2.40, rate_func=linear)

        # 17.6 -> 19.3s: Red 7-phase Dive Save overlay ('STILL ALIVE!')
        self.play(t_real.animate.set_value(17.95), FadeIn(pill_save, scale=0.85), run_time=0.35, rate_func=linear)
        self.play(t_real.animate.set_value(19.00), run_time=1.05, rate_func=linear)
        self.play(t_real.animate.set_value(19.35), FadeOut(pill_save), run_time=0.35, rate_func=linear)

        # 19.35 -> 26.80s: Comeback Winning Smash -> Blue Dive Miss -> Floor Double Bounce 'IN'
        self.play(t_real.animate.set_value(total_real), run_time=total_real - 19.35, rate_func=linear)


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 3: SNAPPY ENDING & ENGAGEMENT CTA (29.0s – 33.0s, 4.0s real)
# ─────────────────────────────────────────────────────────────────────────────
class V4_Ending(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_v4_rigs()
        self.add(build_court())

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
        tr_a1 = CausalTrack(rigs["A1"], [
            TrackPoint(0.0, (-1.35, -4.15), "standing", -1.0, "smooth"),
            TrackPoint(3.4, (-1.20, -4.05), "standing", -1.0, "smooth"),
        ])
        tr_a2 = CausalTrack(rigs["A2"], [
            TrackPoint(0.0, (1.45, -3.35), "standing", 1.0, "smooth"),
            TrackPoint(3.4, (1.35, -3.35), "standing", 1.0, "smooth"),
        ])

        t = ValueTracker(0.0)
        p_grp = always_redraw(lambda: VGroup(
            tr_b2.build_at(t.get_value()),
            tr_b1.build_at(t.get_value()),
            tr_a1.build_at(t.get_value()),
            tr_a2.build_at(t.get_value()),
        ))
        shuttle_settled = build_shuttlecock_v3(np.array([-2.85, -4.45, 0.0]), np.array([-0.2, -1.0, 0.0]), scale=1.22)
        self.add(p_grp, shuttle_settled)

        # Single crisp engagement CTA + pulsing Like heart (no dead screen!)
        cta_pill = make_pill_overlay(ACTIVE_FORMAT.cta_text, bg_color=INK_BLACK, text_color=WHITE, y_pos=6.55)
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
# PREVIEW SCENE (10.5s: Frame-0 Hook + Rally + Smash + Dive Save)
# ─────────────────────────────────────────────────────────────────────────────
class V4_Preview(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        ctrl, cam = build_v4_main_controller()
        self.add(build_court())

        # Segment A (0.0 -> 2.0s): Instant Frame-0 Hook!
        t_sim = ValueTracker(16.55)
        self.camera.frame.set_width(9.0 * 0.84).move_to(np.array([-0.42, 0.80, 0.0]))
        players = always_redraw(lambda: ctrl.build_players_z_sorted(t_sim.get_value()))
        sh = always_redraw(lambda: ctrl.build_shuttle_and_vfx(t_sim.get_value()))
        hook_pill = make_pill_overlay(ACTIVE_FORMAT.hook_text, bg_color=TEAM_RED, y_pos=5.85)
        self.add(players, sh, hook_pill)

        self.play(t_sim.animate.set_value(17.75), run_time=1.65, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeOut(hook_pill), self.camera.frame.animate.set_width(9.0).move_to(ORIGIN), run_time=0.35)

        # Segment B (2.0 -> 10.5s): Jump straight into Rally -> Blue Smash -> Red Dive Save!
        t_sim.set_value(11.0)
        def _cam_upd(frame):
            center, width = cam.evaluate(t_sim.get_value())
            frame.set_width(width)
            frame.move_to(center)
        self.camera.frame.add_updater(_cam_upd)
        self.play(t_sim.animate.set_value(19.0), run_time=8.5, rate_func=linear)


class V4_Thumbnail(Scene):
    """1080x1920 High-CTR Vertical V4 Cover (Blue vs Red 2v2!)."""
    def construct(self):
        self.camera.background_color = BG_COLOR
        rigs = make_v4_rigs()
        self.add(build_court())

        pB2 = rigs["B2"].build_mobject(np.array([0.45,  1.85, 0.0]), POSES_V3["smash_contact"], facing_x=-1.0)
        pB1 = rigs["B1"].build_mobject(np.array([-1.05, 1.35, 0.0]), POSES_V3["ready"],         facing_x=-1.0)
        pA1 = rigs["A1"].build_mobject(np.array([-0.85,-2.65, 0.0]), POSES_V3["dive_reach"],    facing_x=-1.0)
        pA2 = rigs["A2"].build_mobject(np.array([1.35, -3.20, 0.0]), POSES_V3["defense_low"],   facing_x=1.0)

        contact_pt = pB2.racket_head_center
        target_pt = np.array([-1.55, -2.55, 0.0])

        slines = build_speed_lines(target_pt - contact_pt, (contact_pt + target_pt) * 0.5, opacity=0.82, color=TEAM_RED, n_lines=10)
        burst = build_impact_burst(contact_pt, progress=0.22, color=TEAM_RED, max_radius=1.18, n_rays=12)
        trail = Line(contact_pt, contact_pt + (target_pt - contact_pt) * 0.42, color=TEAM_RED, stroke_width=7.0, stroke_opacity=0.65)
        shuttle = build_shuttlecock_v3(contact_pt + (target_pt - contact_pt) * 0.44, target_pt - contact_pt, scale=1.60)

        kicker_bg = RoundedRectangle(
            corner_radius=0.14, width=5.6, height=0.62,
            fill_color=TEAM_RED, fill_opacity=1.0, stroke_width=0,
        ).move_to(np.array([0.0, 7.25, 0.0]))
        kicker = Text(ACTIVE_FORMAT.thumb_kicker, font=MONO_FONT, font_size=24, color=WHITE, weight=BOLD).move_to(kicker_bg)

        main_title = Text("STICKMAN", font=MONO_FONT, font_size=60, color=INK_BLACK, weight=BOLD).move_to(np.array([0.0, 6.32, 0.0]))
        sub_title = Text("BADMINTON", font=MONO_FONT, font_size=48, color=TEAM_BLUE, weight=BOLD).next_to(main_title, DOWN, buff=0.10)

        self.add(pB2, pB1, slines, trail, burst, pA1, pA2, shuttle, kicker_bg, kicker, main_title, sub_title)


# ─────────────────────────────────────────────────────────────────────────────
# BUILD CLI
# ─────────────────────────────────────────────────────────────────────────────
def _run(cmd: list[str]):
    print(">>", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def _hook_audio_events() -> list[AudioEvent]:
    """Exact stylized audio for the 2.2s Hook teaser (Dive Launch -> Contact -> Crowd Ooh)."""
    return [
        AudioEvent(0.25, "PLAYER_JUMP", -0.35),
        AudioEvent(1.55, "SHUTTLECOCK_CONTACT", -0.35, shot_type="dive_save"),
        AudioEvent(1.70, "CROWD_OOH", 0.0),
    ]


def build_preview():
    os.makedirs(OUT_DIR, exist_ok=True)
    manim_bin = "./.manim-env/bin/manim"
    _run([manim_bin, "-r", "540,960", "--fps", "30", "v4/story_engine.py", "V4_Preview"])
    silent_mp4 = "media/videos/story_engine/960p30/V4_Preview.mp4"

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())
    ctrl, _ = build_v4_main_controller()
    # Map segment B [sim 11.0 -> 19.0] linearly onto [2.0 -> 10.5s] (scale 8.5/8.0)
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

    wav = f"{OUT_DIR}/audio_preview_v4.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, dur, wav)

    out_mp4 = f"{OUT_DIR}/preview_v4.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled",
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
    scenes = ["V4_Hook", "V4_MainStory", "V4_Ending"]
    _run([manim_bin, "-r", "1080,1920", "--fps", "30", "v4/story_engine.py", *scenes])

    concat_file = f"{OUT_DIR}/concat_v4.txt"
    with open(concat_file, "w") as f:
        for sc in scenes:
            f.write(f"file '../../media/videos/story_engine/1920p30/{sc}.mp4'\n")

    silent_mp4 = f"{OUT_DIR}/_silent_v4.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", silent_mp4, "-loglevel", "error"])

    # Exact Hook duration for frame-accurate audio offset
    hook_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", "media/videos/story_engine/1920p30/V4_Hook.mp4"],
        text=True,
    ).strip())
    total_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", silent_mp4],
        text=True,
    ).strip())

    ctrl, _ = build_v4_main_controller()
    events = _hook_audio_events() + ctrl.extract_stylized_audio_events(scene_real_offset=hook_dur)

    wav = f"{OUT_DIR}/audio_final_v4.wav"
    StylizedBadmintonAudio(applause_source_video="input/test2.mp4").render(events, total_dur, wav)

    out_mp4 = f"{OUT_DIR}/final_v4.mp4"
    _run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", wav,
        "-c:v", "copy", "-af", "volume=2.0dB,alimiter=limit=0.84:attack=1:release=30:level=disabled",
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
    _run([manim_bin, "-r", "1080,1920", "--format=png", "-s", "v4/story_engine.py", "V4_Thumbnail"])
    _run(["cp", "media/images/story_engine/V4_Thumbnail_ManimCE_v0.22.1.png", f"{OUT_DIR}/thumbnail_v4.png"])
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

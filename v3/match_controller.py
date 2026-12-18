"""
v3/match_controller.py — Unified Causal MatchController & Player State Machines.

Single Source of Truth for:
- Player A & Player B continuous causal tracks (no independent manual tracks,
  continuous facing_x with zero 1-frame flips, automatic split-step, follow-through,
  landing, recovery, and miss-reach on winning point)
- ShuttlePhysics flights locked to exact racket_head_center at every contact
- TimeWarp (simulation time <-> real wall-clock time for brief slow-mo highlights)
- Automatic AUDIO_EVENTS generation strictly synced to ContactEvents
"""

from dataclasses import dataclass
import math
import numpy as np
from manim import Circle, Line, Text, VGroup, BOLD

from v2.animation_engine import catmull_rom, ease_val
from v3 import ACCENT_GOLD, ACCENT_RED, INK_BLACK, MONO_FONT, SUBTLE_GRAY
from v3.objects import build_impact_burst, build_shuttlecock_v3, build_speed_lines
from v3.physics import FlightSegment, ShuttlePhysics
from v3.rig import POSES_V3, StickmanRigV3


@dataclass
class TrackPoint:
    t: float
    pos: tuple[float, float]
    pose: str
    facing_x: float = 1.0
    ease: str = "smooth"


class CausalTrack:
    """Continuous temporal trajectory with Catmull-Rom footwork + continuous facing_x."""

    def __init__(self, rig: StickmanRigV3, points: list[TrackPoint]):
        self.rig = rig
        # Deduplicate nearly-identical timestamps (keep later/higher-priority event)
        pts = sorted(points, key=lambda p: p.t)
        cleaned: list[TrackPoint] = []
        for p in pts:
            if cleaned and abs(p.t - cleaned[-1].t) < 0.04:
                cleaned[-1] = p
            else:
                cleaned.append(p)
        self.pts = cleaned

    def _segment(self, t: float) -> tuple[int, float]:
        if t <= self.pts[0].t:
            return 0, 0.0
        if t >= self.pts[-1].t:
            return len(self.pts) - 2, 1.0
        for i in range(len(self.pts) - 1):
            t0, t1 = self.pts[i].t, self.pts[i + 1].t
            if t0 <= t <= t1:
                return i, (t - t0) / max(1e-6, t1 - t0)
        return len(self.pts) - 2, 1.0

    def sample(self, t: float) -> tuple[np.ndarray, dict, float]:
        i, u_raw = self._segment(t)
        k1, k2 = self.pts[i], self.pts[i + 1]
        u = ease_val(u_raw, k2.ease)

        p0 = np.array([*self.pts[max(0, i - 1)].pos, 0.0])
        p1 = np.array([*k1.pos, 0.0])
        p2 = np.array([*k2.pos, 0.0])
        p3 = np.array([*self.pts[min(len(self.pts) - 1, i + 2)].pos, 0.0])
        pos = catmull_rom(p0, p1, p2, p3, u)

        pose1 = POSES_V3[k1.pose]
        pose2 = POSES_V3[k2.pose]
        pose = {k: pose1[k] + (pose2[k] - pose1[k]) * u for k in pose1}

        # Smooth continuous facing_x (eliminates 1-frame snap flips!)
        facing_x = k1.facing_x + (k2.facing_x - k1.facing_x) * ease_val(u_raw, "smooth")
        return pos, pose, facing_x

    def racket_head_at(self, t: float) -> np.ndarray:
        pos, pose, fx = self.sample(t)
        return self.rig.compute_joints(pos, pose, fx).racket_head_center

    def build_at(self, t: float) -> VGroup:
        pos, pose, fx = self.sample(t)
        return self.rig.build_mobject(pos, pose, fx)


@dataclass
class RallyShot:
    """Canonical rally event driving both Player State Machines & ShuttlePhysics."""
    t_contact: float
    hitter: str                     # "A" or "B"
    hitter_pos: tuple[float, float]
    hitter_facing: float            # +1.0 (right) or -1.0 (left)
    shot_type: str                  # "clear", "lunge_right", "lunge_left", "defense_block", "smash", "dive_save"
    apex_boost: float = 1.5
    drag: float = 0.52
    # Only set on the final rally-ending winning shot:
    t_floor_land: float | None = None
    floor_pos: tuple[float, float] | None = None
    loser_miss_pos: tuple[float, float] | None = None
    loser_miss_facing: float = -1.0


@dataclass
class SlowMoWindow:
    t_sim_start: float
    t_sim_end: float
    stretch_factor: float = 2.2  # 2.2x slower (real_dt = sim_dt * stretch_factor)


class TimeWarp:
    """Maps simulation time <-> real wall-clock time seamlessly for slow-mo windows."""

    def __init__(self, sim_duration: float, windows: list[SlowMoWindow] | None = None):
        self.sim_duration = sim_duration
        self.windows = sorted(windows or [], key=lambda w: w.t_sim_start)

    def sim_to_real(self, t_sim: float) -> float:
        t_real = t_sim
        for w in self.windows:
            if t_sim > w.t_sim_start:
                overlap = min(t_sim, w.t_sim_end) - w.t_sim_start
                t_real += overlap * (w.stretch_factor - 1.0)
        return t_real

    @property
    def real_duration(self) -> float:
        return self.sim_to_real(self.sim_duration)

    def real_to_sim(self, t_real: float) -> float:
        # Piecewise linear exact inverse
        cur_sim = 0.0
        cur_real = 0.0
        for w in self.windows:
            # Normal segment before window
            seg_sim = w.t_sim_start - cur_sim
            if t_real <= cur_real + seg_sim:
                return cur_sim + (t_real - cur_real)
            cur_real += seg_sim
            cur_sim = w.t_sim_start

            # Slow-mo window segment
            win_sim = w.t_sim_end - w.t_sim_start
            win_real = win_sim * w.stretch_factor
            if t_real <= cur_real + win_real:
                return cur_sim + (t_real - cur_real) / w.stretch_factor
            cur_real += win_real
            cur_sim = w.t_sim_end

        return min(self.sim_duration, cur_sim + (t_real - cur_real))


class MatchController:
    """
    Unified causal coordinator:
    Generates Player A & B state-machine tracks, ShuttlePhysics, VFX, and
    synchronized audio events from a single canonical list of RallyShots.
    """

    BASE_A = (0.0, -3.15)
    BASE_B = (0.0, 2.50)

    def __init__(
        self,
        rig_a: StickmanRigV3,
        rig_b: StickmanRigV3,
        shots: list[RallyShot],
        sim_duration: float,
        slow_windows: list[SlowMoWindow] | None = None,
        initial_pos_a: tuple[float, float] = (-0.4, -3.3),
        initial_pos_b: tuple[float, float] = (0.5, 2.7),
    ):
        self.rig_a = rig_a
        self.rig_b = rig_b
        self.shots = sorted(shots, key=lambda s: s.t_contact)
        self.sim_duration = sim_duration
        self.time_warp = TimeWarp(sim_duration, slow_windows)

        self.pts_a: list[TrackPoint] = [TrackPoint(0.0, initial_pos_a, "ready", 1.0, "smooth")]
        self.pts_b: list[TrackPoint] = [TrackPoint(0.0, initial_pos_b, "overhead_prep", -1.0, "smooth")]
        self._raw_audio: list[tuple[float, str, float]] = []

        self._compile_state_machines()
        self.track_a = CausalTrack(self.rig_a, self.pts_a)
        self.track_b = CausalTrack(self.rig_b, self.pts_b)
        self.physics = self._compile_shuttle_physics()

    def _pts_for(self, who: str) -> list[TrackPoint]:
        return self.pts_a if who == "A" else self.pts_b

    def _base_for(self, who: str) -> tuple[float, float]:
        return self.BASE_A if who == "A" else self.BASE_B

    def _pan(self, x: float) -> float:
        return max(-0.65, min(0.65, x / 3.5))

    def _compile_state_machines(self):
        """
        Causal state-machine compiler:
        For every RallyShot, generates:
        - Hitter's full biomechanical sequence (Prep -> Contact -> Follow-through -> Landing -> Recovery)
        - Receiver's causal reaction (Split-Step right before opponent's contact -> Track/Move toward next intercept)
        - Auto-generated audio events at exact sim timestamps
        """
        for idx, s in enumerate(self.shots):
            h_pts = self._pts_for(s.hitter)
            opp = "B" if s.hitter == "A" else "A"
            o_pts = self._pts_for(opp)
            tc = s.t_contact
            x, y = s.hitter_pos
            f = s.hitter_facing
            bx, by = self._base_for(s.hitter)

            # Determine available time before next hit by the SAME player (for recovery)
            next_same_t = self.sim_duration
            for nxt in self.shots[idx + 1:]:
                if nxt.hitter == s.hitter:
                    next_same_t = nxt.t_contact
                    break

            # ── 1. HITTER BIOMECHANICAL STATE MACHINE ────────────────────────
            if s.shot_type == "smash":
                # 7/8-phase continuous Smash: Prep -> Takeoff -> Rotate -> Accel -> Contact -> Follow -> Land -> Recover
                h_pts.extend([
                    TrackPoint(tc - 1.25, (x - 0.12 * f, y - 0.18), "smash_prep",    f, "smooth"),
                    TrackPoint(tc - 0.78, (x - 0.06 * f, y - 0.10), "smash_jump",    f, "decel"),
                    TrackPoint(tc - 0.44, (x - 0.02 * f, y - 0.04), "smash_rotate",  f, "smooth"),
                    TrackPoint(tc - 0.18, (x,            y - 0.01), "smash_accel",   f, "accel"),
                    TrackPoint(tc,        (x,            y),        "smash_contact", f, "accel"),
                    TrackPoint(tc + 0.55, (x + 0.05 * f, y + 0.08), "smash_follow",  f, "decel"),
                    TrackPoint(tc + 1.05, (x + 0.08 * f, y + 0.12), "smash_land",    f, "decel"),
                    TrackPoint(min(tc + 1.65, next_same_t - 0.6), (bx, by), "smash_recover", f, "smooth"),
                ])
                self._raw_audio.append((tc - 1.25, "footstep",  self._pan(x)))
                self._raw_audio.append((tc - 0.78, "squeak",    self._pan(x)))
                self._raw_audio.append((tc,        "smash",     self._pan(x)))
                self._raw_audio.append((tc + 0.14, "crowd_ooh", 0.0))
                self._raw_audio.append((tc + 1.05, "footstep",  self._pan(x)))

            elif s.shot_type == "dive_save":
                # 7-phase Defensive Dive Save: Run -> Plant Foot -> Launch -> Reach -> Contact -> Landing -> Recovery
                h_pts.extend([
                    TrackPoint(tc - 1.65, (x - 0.95 * f, y + 0.65), "dive_run",     f, "smooth"),
                    TrackPoint(tc - 1.15, (x - 0.55 * f, y + 0.30), "dive_plant",   f, "decel"),
                    TrackPoint(tc - 0.68, (x - 0.30 * f, y + 0.10), "dive_launch",  f, "accel"),
                    TrackPoint(tc - 0.25, (x - 0.08 * f, y + 0.02), "dive_reach",   f, "smooth"),
                    TrackPoint(tc,        (x,            y),        "dive_contact", f, "accel"),
                    TrackPoint(tc + 0.78, (x + 0.10 * f, y),        "dive_land",    f, "decel"),
                    TrackPoint(tc + 1.65, (x - 0.35 * f, y + 0.50), "dive_recover", -f, "smooth"),
                ])
                self._raw_audio.append((tc - 1.15, "squeak",    self._pan(x)))
                self._raw_audio.append((tc,        "hit",       self._pan(x)))
                self._raw_audio.append((tc + 0.12, "crowd_wow", 0.0))
                self._raw_audio.append((tc + 0.78, "footstep",  self._pan(x)))

            elif s.shot_type == "clear":
                h_pts.extend([
                    TrackPoint(max(0.0, tc - 0.45), (x, y), "overhead_prep",    f, "smooth"),
                    TrackPoint(tc,                  (x, y), "overhead_contact", f, "accel"),
                    TrackPoint(tc + 0.55, (x - 0.15 * f, y - 0.12), "overhead_follow", f, "decel"),
                    TrackPoint(min(tc + 1.25, next_same_t - 0.7), (bx, by), "ready", f, "smooth"),
                ])
                self._raw_audio.append((tc, "hit", self._pan(x)))

            elif s.shot_type == "defense_block":
                h_pts.extend([
                    TrackPoint(tc - 0.55, (x, y), "defense_low",   f, "smooth"),
                    TrackPoint(tc,        (x, y), "defense_block", f, "accel"),
                    TrackPoint(min(tc + 0.85, next_same_t - 0.6), (bx, by), "ready", f, "smooth"),
                ])
                self._raw_audio.append((tc, "hit", self._pan(x)))

            else:
                # "lunge_right" or "lunge_left"
                pose_hit = "lunge_front" if s.shot_type == "lunge_right" else "lunge_left"
                h_pts.extend([
                    TrackPoint(tc - 0.85, ((x + bx) * 0.5, (y + by) * 0.5), "run_a", f, "smooth"),
                    TrackPoint(tc,        (x, y), pose_hit, f, "decel"),
                    TrackPoint(min(tc + 0.90, next_same_t - 0.6), (bx, by), "ready", f, "smooth"),
                ])
                self._raw_audio.append((tc - 0.12, "footstep", self._pan(x)))
                self._raw_audio.append((tc,        "hit",      self._pan(x)))

            # ── 2. OPPONENT CAUSAL REACTION (SPLIT-STEP -> TRACK -> MOVE) ────
            obx, oby = self._base_for(opp)
            # Inject athletic split-step right before hitter's contact so opponent NEVER stands frozen
            next_shot = self.shots[idx + 1] if idx + 1 < len(self.shots) else None
            if next_shot is not None and next_shot.hitter == opp:
                if next_shot.shot_type != "dive_save" and (next_shot.t_contact - tc) > 0.85:
                    o_pts.append(TrackPoint(max(0.05, tc - 0.10), (obx, oby), "split_step", -f, "smooth"))
            elif s.floor_pos is None and s.shot_type == "dive_save":
                # Even on an open-ended preview dive save, opponent reacts with split-step
                o_pts.append(TrackPoint(max(0.05, tc - 0.12), (obx, oby), "split_step", 1.0, "smooth"))
            elif s.floor_pos is not None and s.t_floor_land is not None:
                # Winning point! Opponent reacts with split-step -> urgent run -> desperate MISS REACH!
                mx, my = s.loser_miss_pos if s.loser_miss_pos else (s.floor_pos[0] * 0.65, s.floor_pos[1] - 0.25)
                mf = s.loser_miss_facing
                o_pts.extend([
                    TrackPoint(tc - 0.12, (obx, oby), "defense_low", mf, "smooth"),
                    TrackPoint(s.t_floor_land - 0.20, ((obx + mx) * 0.5, (oby + my) * 0.5), "run_a", mf, "accel"),
                    TrackPoint(s.t_floor_land + 0.05, (mx, my), "miss_reach", mf, "decel"),
                    TrackPoint(s.t_floor_land + 1.35, (mx * 0.85, my), "smash_land", mf, "smooth"),
                    TrackPoint(self.sim_duration,     (mx * 0.80, my), "standing",   mf, "smooth"),
                ])
                # Winner recovers cleanly to standing after winning smash
                h_pts.append(TrackPoint(self.sim_duration, (bx, by + 0.25), "standing", 1.0, "smooth"))
                # Floor double-bounce + arena crowd roar & applause when winning point lands IN!
                self._raw_audio.append((s.t_floor_land,        "footstep",   self._pan(s.floor_pos[0])))
                self._raw_audio.append((s.t_floor_land + 0.10, "crowd_roar", 0.0))
                self._raw_audio.append((s.t_floor_land + 0.42, "footstep",   self._pan(s.floor_pos[0])))

        # Slow-mo whoosh cues auto-synced to SlowMoWindows
        for w in self.time_warp.windows:
            self._raw_audio.append((w.t_sim_start, "whoosh", 0.0))

    def _compile_shuttle_physics(self) -> ShuttlePhysics:
        segments: list[FlightSegment] = []
        for idx, s in enumerate(self.shots):
            h_track = self.track_a if s.hitter == "A" else self.track_b
            p_start = h_track.racket_head_at(s.t_contact)

            if s.floor_pos is not None and s.t_floor_land is not None:
                p_end = np.array([s.floor_pos[0], s.floor_pos[1], 0.0])
                t_end = s.t_floor_land
                ends_on_floor = True
            elif idx + 1 < len(self.shots):
                nxt = self.shots[idx + 1]
                r_track = self.track_a if nxt.hitter == "A" else self.track_b
                p_end = r_track.racket_head_at(nxt.t_contact)
                t_end = nxt.t_contact
                ends_on_floor = False
            else:
                # Preview or open-ended rally tail: fly cleanly to opposite court
                p_end = np.array([0.0, -2.5 if s.hitter == "B" else 2.5, 0.0])
                t_end = self.sim_duration
                ends_on_floor = False

            segments.append(
                FlightSegment(
                    t_start=s.t_contact,
                    t_end=t_end,
                    p_start=p_start,
                    p_end=p_end,
                    apex_boost=s.apex_boost,
                    drag=s.drag,
                    is_smash=(s.shot_type == "smash"),
                    is_dive_save=(s.shot_type == "dive_save"),
                    ends_on_floor=ends_on_floor,
                )
            )
        return ShuttlePhysics(segments)

    def audio_events_real(self, scene_real_offset: float = 0.0) -> list[tuple[float, str, float]]:
        """Auto-generated audio events mapped accurately through TimeWarp."""
        out = []
        for t_sim, kind, pan in self._raw_audio:
            t_real = scene_real_offset + self.time_warp.sim_to_real(t_sim)
            out.append((round(t_real, 4), kind, pan))
        return sorted(out, key=lambda e: e[0])

    def build_shuttle_and_vfx(self, t_sim: float) -> VGroup:
        """
        Draws:
        1. Motion trail UNDERNEATH shuttlecock (never obscures shuttle!)
        2. Speed lines during smash
        3. Contact impact bursts at exact contact points
        4. Floor bounce ripple + 'IN' indicator when winning shot lands
        5. High-visibility V3 shuttlecock ON TOP
        """
        group = VGroup()
        pos, vel, seg, status = self.physics.state_at(t_sim)

        # 1. Motion trail (rendered first so shuttlecock sits cleanly on top)
        if seg is not None and status == "IN_PLAY":
            t_dur = 0.32 if seg.is_smash else 0.20
            pts = self.physics.trail_points(t_sim, duration=t_dur, n_samples=10)
            if len(pts) >= 2:
                t_col = ACCENT_RED if seg.is_smash else (INK_BLACK if seg.is_dive_save else SUBTLE_GRAY)
                max_w = 5.8 if seg.is_smash else 3.6
                for i in range(len(pts) - 1):
                    frac = (i + 1) / (len(pts) - 1)
                    group.add(Line(pts[i], pts[i + 1], color=t_col, stroke_width=max_w * frac, stroke_opacity=0.52 * frac))

            # 2. Smash speed lines
            if seg.is_smash:
                u = (t_sim - seg.t_start) / max(1e-6, seg.t_end - seg.t_start)
                op = math.sin(min(1.0, u * 1.35) * math.pi)
                group.add(build_speed_lines(seg.p_end - seg.p_start, (seg.p_start + seg.p_end) * 0.5, op, color=ACCENT_GOLD, n_lines=9))

        # 3. Exact contact impact bursts
        for f_seg in self.physics.segments:
            dt = t_sim - f_seg.t_start
            if f_seg.is_smash and 0.0 <= dt <= 0.42:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.42, color=ACCENT_RED, max_radius=1.15, n_rays=12))
            elif f_seg.is_dive_save and 0.0 <= dt <= 0.45:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.45, color=ACCENT_RED, max_radius=0.90, n_rays=8))
            elif 0.0 <= dt <= 0.20:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.20, color=INK_BLACK, max_radius=0.45, n_rays=6))

        # 4. Winning floor-touch visual proof (double ripple + crisp 'IN' marker)
        last_seg = self.physics.segments[-1] if self.physics.segments else None
        if last_seg and last_seg.ends_on_floor and t_sim >= last_seg.t_end:
            dt_land = t_sim - last_seg.t_end
            if dt_land <= 1.1:
                p = dt_land / 1.1
                group.add(
                    Circle(
                        radius=0.20 + 0.65 * p,
                        color=ACCENT_RED,
                        stroke_width=3.8 * (1.0 - p),
                        stroke_opacity=1.0 - p,
                    ).move_to(last_seg.p_end)
                )
            if 0.10 <= dt_land <= 2.2:
                in_op = min(1.0, (dt_land - 0.10) / 0.25) * (1.0 if dt_land < 1.8 else max(0.0, (2.2 - dt_land) / 0.4))
                in_tag = Text("IN", font=MONO_FONT, font_size=24, color=ACCENT_RED, weight=BOLD)
                in_tag.set_opacity(in_op)
                in_tag.move_to(last_seg.p_end + np.array([0.0, 0.55, 0.0]))
                group.add(in_tag)

        # 5. Shuttlecock ON TOP (1.28x mobile-readable, 1.38x during smash)
        sh_scale = 1.38 if (seg and seg.is_smash and status == "IN_PLAY") else 1.28
        group.add(build_shuttlecock_v3(pos, vel, scale=sh_scale))
        return group

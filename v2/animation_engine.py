"""
v2/animation_engine.py — Continuous Motion & Contact Synchronization Engine.

Replaces V1's discontinuous beat-by-beat pose swaps with:
- Catmull-Rom spline footwork paths (continuous velocity, no sharp corners)
- Cubic Hermite pose interpolation with selectable athletic easing
  ("smooth", "accel" for racket snap, "decel" for landing/follow-through)
- Exact Contact Detection: every shuttle flight's start/end coordinates are
  computed directly from the hitter/receiver StickmanRig's `racket_head_center`
  at the exact contact timestamp.
"""

from dataclasses import dataclass
import math
import numpy as np
from manim import VGroup

from v2 import ACCENT_GOLD, ACCENT_RED, INK_BLACK, SUBTLE_GRAY
from v2.objects import ShuttleFlight, build_impact_burst, build_shuttlecock, build_speed_lines
from v2.rig import POSES_V2, StickmanRig


def ease_val(u: float, mode: str = "smooth") -> float:
    u = max(0.0, min(1.0, u))
    if mode == "linear":
        return u
    if mode == "accel":
        # Explosive acceleration (ideal for smash racket acceleration into contact)
        return u * u * u
    if mode == "decel":
        # Fast launch, smooth absorption (ideal for follow-through & landing)
        inv = 1.0 - u
        return 1.0 - inv * inv * inv
    # Default: smooth Hermite cubic
    return u * u * (3.0 - 2.0 * u)


def catmull_rom(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, u: float) -> np.ndarray:
    u2 = u * u
    u3 = u2 * u
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * u
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u3
    )


@dataclass
class Keyframe:
    t: float
    pos: tuple[float, float]
    pose: str
    facing: int = 1
    ease: str = "smooth"


class CharacterTrack:
    """Continuous temporal trajectory for a StickmanRig across an entire scene."""

    def __init__(self, rig: StickmanRig, keyframes: list[Keyframe]):
        self.rig = rig
        self.kfs = sorted(keyframes, key=lambda k: k.t)

    def _find_segment(self, t: float) -> tuple[int, float]:
        if t <= self.kfs[0].t:
            return 0, 0.0
        if t >= self.kfs[-1].t:
            return len(self.kfs) - 2, 1.0
        for i in range(len(self.kfs) - 1):
            t0, t1 = self.kfs[i].t, self.kfs[i + 1].t
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                return i, u
        return len(self.kfs) - 2, 1.0

    def sample(self, t: float) -> tuple[np.ndarray, dict, int]:
        i, u_raw = self._find_segment(t)
        k1 = self.kfs[i]
        k2 = self.kfs[i + 1]
        u = ease_val(u_raw, k2.ease)

        # Catmull-Rom spline for continuous footwork position
        p0 = np.array([*self.kfs[max(0, i - 1)].pos, 0.0])
        p1 = np.array([*k1.pos, 0.0])
        p2 = np.array([*k2.pos, 0.0])
        p3 = np.array([*self.kfs[min(len(self.kfs) - 1, i + 2)].pos, 0.0])
        pos = catmull_rom(p0, p1, p2, p3, u)

        # Pose interpolation
        pose1 = POSES_V2[k1.pose]
        pose2 = POSES_V2[k2.pose]
        pose = {key: pose1[key] + (pose2[key] - pose1[key]) * u for key in pose1}

        facing = k1.facing if u_raw < 0.5 else k2.facing
        return pos, pose, facing

    def racket_head_at(self, t: float) -> np.ndarray:
        pos, pose, facing = self.sample(t)
        return self.rig.compute_joints(pos, pose, facing).racket_head_center

    def build_at(self, t: float) -> VGroup:
        pos, pose, facing = self.sample(t)
        return self.rig.build_mobject(pos, pose, facing)


@dataclass
class ShotSpec:
    t_start: float
    t_end: float
    hitter: str          # "A" or "B"
    apex_boost: float = 1.5
    drag: float = 0.55
    is_smash: bool = False
    is_dive_save: bool = False
    land_pos: tuple[float, float] | None = None  # If point ends on floor instead of receiver's racket


class RallyCoordinator:
    """
    Links Player A track, Player B track, Shuttlecock flights, and Contact VFX
    so every contact point is mathematically exact on the racket head.
    """

    def __init__(self, track_a: CharacterTrack, track_b: CharacterTrack, shots: list[ShotSpec]):
        self.track_a = track_a
        self.track_b = track_b
        self.shots = sorted(shots, key=lambda s: s.t_start)
        self.flights: list[ShuttleFlight] = []
        self._resolve_flights()

    def _track_for(self, who: str) -> CharacterTrack:
        return self.track_a if who == "A" else self.track_b

    def _resolve_flights(self):
        self.flights = []
        for idx, shot in enumerate(self.shots):
            hitter_track = self._track_for(shot.hitter)
            receiver = "B" if shot.hitter == "A" else "A"
            recv_track = self._track_for(receiver)

            p_start = hitter_track.racket_head_at(shot.t_start)
            if shot.land_pos is not None:
                p_end = np.array([shot.land_pos[0], shot.land_pos[1], 0.0])
            else:
                p_end = recv_track.racket_head_at(shot.t_end)

            trail_color = ACCENT_RED if shot.is_smash else (INK_BLACK if shot.is_dive_save else SUBTLE_GRAY)
            trail_w = 6.2 if shot.is_smash else 4.0
            scale = 1.15 if shot.is_smash else 1.0

            self.flights.append(
                ShuttleFlight(
                    t_start=shot.t_start,
                    t_end=shot.t_end,
                    p_start=p_start,
                    p_end=p_end,
                    apex_boost=shot.apex_boost,
                    drag=shot.drag,
                    trail_color=trail_color,
                    trail_width=trail_w,
                    shuttle_scale=scale,
                )
            )

    def active_flight(self, t: float) -> tuple[ShotSpec | None, ShuttleFlight | None]:
        if not self.flights:
            return None, None
        for shot, fl in zip(self.shots, self.flights):
            if fl.t_start <= t <= fl.t_end:
                return shot, fl
        if t < self.flights[0].t_start:
            return self.shots[0], self.flights[0]
        return self.shots[-1], self.flights[-1]

    def build_shuttle_and_vfx(self, t: float) -> VGroup:
        group = VGroup()
        shot, fl = self.active_flight(t)
        if fl is None:
            return group

        # Motion trail & shuttlecock (never disappears or teleports)
        trail_dur = 0.34 if (shot and shot.is_smash) else 0.22
        if fl.t_start <= t <= fl.t_end:
            group.add(fl.build_trail(t, trail_duration=trail_dur))
            pos = fl.position(t)
            vel = fl.velocity(t)
        elif t < fl.t_start:
            pos = fl.p_start
            vel = fl.velocity(fl.t_start)
        else:
            pos = fl.p_end
            vel = np.array([0.0, -1.0, 0.0])

        # Speed lines during smash flight
        if shot and shot.is_smash and fl.t_start <= t <= fl.t_end:
            u = (t - fl.t_start) / max(1e-6, fl.t_end - fl.t_start)
            op = math.sin(min(1.0, u * 1.4) * math.pi)
            group.add(build_speed_lines(fl.p_end - fl.p_start, (fl.p_start + fl.p_end) * 0.5, op, color=ACCENT_GOLD, n_lines=9))

        # Contact impact bursts synchronized to exact shot start
        for s_item, f_item in zip(self.shots, self.flights):
            dt = t - f_item.t_start
            if s_item.is_smash and 0.0 <= dt <= 0.42:
                group.add(build_impact_burst(f_item.p_start, dt / 0.42, color=ACCENT_RED, max_radius=1.12, n_rays=12))
            elif s_item.is_dive_save and 0.0 <= dt <= 0.45:
                group.add(build_impact_burst(f_item.p_start, dt / 0.45, color=ACCENT_RED, max_radius=0.88, n_rays=8))
            elif 0.0 <= dt <= 0.22:
                group.add(build_impact_burst(f_item.p_start, dt / 0.22, color=INK_BLACK, max_radius=0.45, n_rays=6))

        group.add(build_shuttlecock(pos, vel, scale=fl.shuttle_scale))
        return group

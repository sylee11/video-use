"""
v3/physics.py — Pure Badminton Shuttlecock Physics (Decoupled from Rendering).

Simulates continuous shuttlecock motion across an entire rally:
- Aerodynamic drag deceleration (authentic fast exit + steep feather drop)
- Exact contact continuity (start/end locked to racket_head_center)
- Floor double-bounce physics when a rally-ending shot lands in court
"""

from dataclasses import dataclass
import math
import numpy as np


@dataclass
class FlightSegment:
    t_start: float
    t_end: float
    p_start: np.ndarray
    p_end: np.ndarray
    apex_boost: float = 1.5
    drag: float = 0.55
    is_smash: bool = False
    is_dive_save: bool = False
    ends_on_floor: bool = False
    ground_start: np.ndarray | None = None
    ground_end: np.ndarray | None = None

    def _u_drag(self, u: float) -> float:
        u = max(0.0, min(1.0, u))
        if self.drag <= 1e-4:
            return u
        return (1.0 - math.exp(-self.drag * 2.2 * u)) / (1.0 - math.exp(-self.drag * 2.2))

    def position(self, t: float) -> np.ndarray:
        if self.t_end <= self.t_start:
            return self.p_end.copy()
        u = max(0.0, min(1.0, (t - self.t_start) / (self.t_end - self.t_start)))
        ud = self._u_drag(u)
        pos = (1.0 - ud) * self.p_start + ud * self.p_end
        # Asymmetric aerodynamic arc: rises cleanly, drops steeper on high clears due to feather drag
        arc = 4.0 * (u ** 0.90) * (1.0 - u) * self.apex_boost
        return pos + np.array([0.0, arc, 0.0])

    def ground_position(self, t: float) -> np.ndarray:
        """2.5D projected ground-shadow coordinate on the court plane."""
        g0 = self.ground_start if self.ground_start is not None else np.array([self.p_start[0], self.p_start[1] - 0.8, 0.0])
        g1 = self.ground_end if self.ground_end is not None else (self.p_end if self.ends_on_floor else np.array([self.p_end[0], self.p_end[1] - 0.8, 0.0]))
        if self.t_end <= self.t_start:
            return g1.copy()
        u = max(0.0, min(1.0, (t - self.t_start) / (self.t_end - self.t_start)))
        ud = self._u_drag(u)
        return (1.0 - ud) * g0 + ud * g1

    def height_above_court(self, t: float) -> float:
        """Visual height z >= 0 between shuttlecock and its court shadow."""
        pos = self.position(t)
        g = self.ground_position(t)
        return max(0.0, float(pos[1] - g[1]))

    def velocity(self, t: float) -> np.ndarray:
        dt = 0.008
        t0 = max(self.t_start, t - dt)
        t1 = min(self.t_end, t + dt)
        if t1 <= t0:
            return self.p_end - self.p_start
        return (self.position(t1) - self.position(t0)) / (t1 - t0)


class ShuttlePhysics:
    """Continuous rally-long shuttlecock physics with floor double-bounce."""

    def __init__(self, segments: list[FlightSegment]):
        self.segments = sorted(segments, key=lambda s: s.t_start)

    def _bounce_state(self, seg: FlightSegment, dt: float) -> tuple[np.ndarray, np.ndarray]:
        """Realistic 2-hop damped floor bounce after landing at seg.p_end."""
        # Drift slightly in the shot's horizontal landing direction
        horiz = seg.p_end - seg.p_start
        horiz[1] = 0.0
        horiz[2] = 0.0
        h_dir = horiz / (np.linalg.norm(horiz) + 1e-6)

        if dt <= 0.42:
            # First hop
            u = dt / 0.42
            pos = seg.p_end + h_dir * (0.32 * u) + np.array([0.0, 0.34 * 4.0 * u * (1.0 - u), 0.0])
            vel = h_dir * 0.75 + np.array([0.0, 0.34 * 4.0 * (1.0 - 2.0 * u) / 0.42, 0.0])
            return pos, vel
        elif dt <= 0.72:
            # Second smaller hop
            u = (dt - 0.42) / 0.30
            p1 = seg.p_end + h_dir * 0.32
            pos = p1 + h_dir * (0.14 * u) + np.array([0.0, 0.12 * 4.0 * u * (1.0 - u), 0.0])
            vel = h_dir * 0.45 + np.array([0.0, 0.12 * 4.0 * (1.0 - 2.0 * u) / 0.30, 0.0])
            return pos, vel
        else:
            # Settled on court surface
            pos = seg.p_end + h_dir * 0.46
            return pos, np.array([h_dir[0] * 0.2, -1.0, 0.0])

    def state_at(self, t: float) -> tuple[np.ndarray, np.ndarray, FlightSegment | None, str]:
        """
        Returns (position, velocity, active_segment, status)
        where status in {'WAITING', 'IN_PLAY', 'BOUNCING', 'SETTLED'}.
        """
        if not self.segments:
            return np.zeros(3), np.array([0.0, -1.0, 0.0]), None, "SETTLED"

        if t < self.segments[0].t_start:
            s0 = self.segments[0]
            return s0.p_start.copy(), s0.velocity(s0.t_start), s0, "WAITING"

        for seg in self.segments:
            if seg.t_start <= t <= seg.t_end:
                return seg.position(t), seg.velocity(t), seg, "IN_PLAY"

        last = self.segments[-1]
        if last.ends_on_floor and t > last.t_end:
            dt = t - last.t_end
            pos, vel = self._bounce_state(last, dt)
            status = "BOUNCING" if dt <= 0.72 else "SETTLED"
            return pos, vel, last, status

        return last.p_end.copy(), np.array([0.0, -1.0, 0.0]), last, "SETTLED"

    def shadow_at(self, t: float) -> tuple[np.ndarray, float]:
        """Returns (ground_shadow_pos, height_z) for 2.5D elevation readability."""
        pos, _, seg, status = self.state_at(t)
        if seg is None:
            return pos.copy(), 0.0
        if status == "IN_PLAY":
            g = seg.ground_position(t)
            return g, max(0.0, float(pos[1] - g[1]))
        if status == "WAITING":
            g = seg.ground_position(seg.t_start)
            return g, max(0.0, float(pos[1] - g[1]))
        if status == "BOUNCING":
            # Shadow tracks directly underneath horizontal bounce path on court floor
            g = np.array([pos[0], seg.p_end[1], 0.0])
            return g, max(0.0, float(pos[1] - g[1]))
        return pos.copy(), 0.0

    def trail_points(self, t: float, duration: float = 0.24, n_samples: int = 11) -> list[np.ndarray]:
        _, _, seg, status = self.state_at(t)
        if seg is None or status != "IN_PLAY":
            return []
        t0 = max(seg.t_start, t - duration)
        if t <= t0 + 0.008:
            return []
        ts = np.linspace(t0, t, n_samples)
        return [seg.position(float(ti)) for ti in ts]

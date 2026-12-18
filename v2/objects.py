"""
v2/objects.py — Badminton Object System (Racket, Shuttlecock, Court, VFX).

- BadmintonRacket: Handle (grip), Shaft, Throat/T-joint, Frame, String bed.
- Shuttlecock: Cork head, feathered skirt with rib lines, velocity-aligned.
- ShuttleFlight: Aerodynamic drag + parabolic trajectory locked to exact contact points.
"""

from dataclasses import dataclass
import math
import numpy as np
from manim import Circle, Dot, Ellipse, Line, Polygon, VGroup, WHITE, TAU

from v2 import ACCENT_RED, BG_COLOR, COURT_FILL, COURT_LINE, INK_BLACK, NET_COLOR


def build_badminton_racket(
    wrist_pos: np.ndarray,
    racket_dir: np.ndarray,
    scale: float = 1.0,
    accent_color: str | None = None,
    stroke_w: float = 5.0,
    bones=None,
) -> VGroup:
    """Detailed minimalist badminton racket locked to wrist_pos."""
    d = racket_dir / (np.linalg.norm(racket_dir) + 1e-6)
    perp = np.array([-d[1], d[0], 0.0])
    s = scale

    handle_len = (bones.racket_handle if bones else 0.14) * s
    shaft_len = (bones.racket_shaft if bones else 0.28) * s
    head_h = (bones.racket_head_h if bones else 0.38) * s
    head_w = (bones.racket_head_w if bones else 0.27) * s

    # 1. Handle (grip) anchored at wrist
    handle_start = wrist_pos - d * (0.03 * s)
    handle_end = wrist_pos + d * handle_len
    handle = Line(handle_start, handle_end, color=INK_BLACK, stroke_width=stroke_w * 0.95)

    # 2. Shaft
    throat_pt = handle_end + d * shaft_len
    shaft = Line(handle_end, throat_pt, color=INK_BLACK, stroke_width=stroke_w * 0.50)

    # 3. T-joint / Throat V-brace
    throat_l = throat_pt + d * (0.06 * s) - perp * (0.045 * s)
    throat_r = throat_pt + d * (0.06 * s) + perp * (0.045 * s)
    t_left = Line(throat_pt, throat_l, color=INK_BLACK, stroke_width=stroke_w * 0.45)
    t_right = Line(throat_pt, throat_r, color=INK_BLACK, stroke_width=stroke_w * 0.45)

    # 4. Racket Head & Frame
    head_center = throat_pt + d * (head_h * 0.52)
    angle_rad = math.atan2(d[1], d[0]) - math.pi / 2.0
    rim_color = accent_color if accent_color else INK_BLACK

    frame_outer = Ellipse(
        width=head_w,
        height=head_h,
        color=rim_color,
        stroke_width=stroke_w * 0.62,
        fill_color=BG_COLOR,
        fill_opacity=0.28,
    )
    frame_outer.rotate(angle_rad)
    frame_outer.move_to(head_center)

    # 5. Subtle minimalist string bed (2 vertical + 2 horizontal strings)
    strings = VGroup()
    for frac in (-0.28, 0.28):
        # Longitudinal strings
        half_len = head_h * 0.44 * math.sqrt(max(0.0, 1.0 - (frac * 2) ** 2))
        c = head_center + perp * (frac * head_w)
        strings.add(Line(c - d * half_len, c + d * half_len, color=INK_BLACK, stroke_width=0.9, stroke_opacity=0.35))
        # Cross strings
        half_w = head_w * 0.44 * math.sqrt(max(0.0, 1.0 - (frac * 2) ** 2))
        c2 = head_center + d * (frac * head_h)
        strings.add(Line(c2 - perp * half_w, c2 + perp * half_w, color=INK_BLACK, stroke_width=0.9, stroke_opacity=0.35))

    return VGroup(strings, t_left, t_right, shaft, handle, frame_outer)


def build_shuttlecock(pos: np.ndarray, vel_vec: np.ndarray | None = None, scale: float = 1.0) -> VGroup:
    """High-visibility badminton shuttlecock: cork head + tapered feathered skirt + ribs."""
    s = scale
    cork = Circle(radius=0.078 * s, color=INK_BLACK, fill_color=INK_BLACK, fill_opacity=1.0, stroke_width=1.5)
    collar = Line(
        np.array([-0.072 * s, 0.045 * s, 0.0]),
        np.array([0.072 * s, 0.045 * s, 0.0]),
        color=ACCENT_RED,
        stroke_width=2.2 * s,
    )
    skirt = Polygon(
        np.array([-0.065 * s, 0.045 * s, 0.0]),
        np.array([-0.155 * s, 0.275 * s, 0.0]),
        np.array([0.155 * s, 0.275 * s, 0.0]),
        np.array([0.065 * s, 0.045 * s, 0.0]),
        color=INK_BLACK,
        stroke_width=2.2,
        fill_color=WHITE,
        fill_opacity=0.96,
    )
    rib_l = Line(np.array([-0.03 * s, 0.05 * s, 0.0]), np.array([-0.075 * s, 0.27 * s, 0.0]), color=INK_BLACK, stroke_width=1.2, stroke_opacity=0.65)
    rib_r = Line(np.array([0.03 * s, 0.05 * s, 0.0]), np.array([0.075 * s, 0.27 * s, 0.0]), color=INK_BLACK, stroke_width=1.2, stroke_opacity=0.65)

    shuttle = VGroup(skirt, rib_l, rib_r, collar, cork)
    if vel_vec is not None and np.linalg.norm(vel_vec[:2]) > 1e-4:
        ang = math.atan2(vel_vec[1], vel_vec[0]) + math.pi / 2.0
        shuttle.rotate(ang, about_point=np.zeros(3))
    shuttle.move_to(pos)
    return shuttle


@dataclass
class ShuttleFlight:
    """
    Aerodynamic shuttlecock flight between exact racket contact points.
    `drag` > 0 simulates authentic badminton deceleration (fast off racket, steep drop).
    """
    t_start: float
    t_end: float
    p_start: np.ndarray
    p_end: np.ndarray
    apex_boost: float = 1.6
    drag: float = 0.55
    trail_color: str = INK_BLACK
    trail_width: float = 4.2
    shuttle_scale: float = 1.0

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
        # Asymmetric parabolic arc (rises fast, drops steeper due to feather drag)
        arc = 4.0 * u * (1.0 - u) * self.apex_boost
        pos = pos + np.array([0.0, arc, 0.0])
        return pos

    def velocity(self, t: float) -> np.ndarray:
        dt = 0.01
        t0 = max(self.t_start, t - dt)
        t1 = min(self.t_end, t + dt)
        if t1 <= t0:
            return self.p_end - self.p_start
        return (self.position(t1) - self.position(t0)) / (t1 - t0)

    def build_trail(self, t: float, trail_duration: float = 0.24) -> VGroup:
        t0 = max(self.t_start, t - trail_duration)
        if t <= t0 + 0.008:
            return VGroup()
        n = 10
        ts = np.linspace(t0, t, n + 1)
        segs = VGroup()
        for i in range(n):
            frac = (i + 1) / n
            a = self.position(ts[i])
            b = self.position(ts[i + 1])
            segs.add(Line(a, b, color=self.trail_color, stroke_width=self.trail_width * frac, stroke_opacity=0.62 * frac))
        return segs


def build_court() -> VGroup:
    """Minimalist 9:16 perspective badminton court with clean safe-area framing."""
    bl = np.array([-3.65, -5.55, 0.0])
    br = np.array([3.65, -5.55, 0.0])
    tr = np.array([2.65, 5.15, 0.0])
    tl = np.array([-2.65, 5.15, 0.0])

    surface = Polygon(bl, br, tr, tl, fill_color=COURT_FILL, fill_opacity=1.0, stroke_color=COURT_LINE, stroke_width=3.0)

    left_singles = Line(np.array([-3.05, -5.55, 0.0]), np.array([-2.20, 5.15, 0.0]), color=COURT_LINE, stroke_width=2.2)
    right_singles = Line(np.array([3.05, -5.55, 0.0]), np.array([2.20, 5.15, 0.0]), color=COURT_LINE, stroke_width=2.2)

    near_svc = Line(np.array([-3.40, -1.60, 0.0]), np.array([3.40, -1.60, 0.0]), color=COURT_LINE, stroke_width=2.2)
    far_svc = Line(np.array([-2.92, 2.20, 0.0]), np.array([2.92, 2.20, 0.0]), color=COURT_LINE, stroke_width=2.2)
    center_near = Line(np.array([0.0, -5.55, 0.0]), np.array([0.0, -1.60, 0.0]), color=COURT_LINE, stroke_width=2.0)
    center_far = Line(np.array([0.0, 2.20, 0.0]), np.array([0.0, 5.15, 0.0]), color=COURT_LINE, stroke_width=2.0)

    net_y = 0.35
    net_h = 0.54
    net_l, net_r = -3.32, 3.32
    net_top = Line(np.array([net_l, net_y + net_h, 0.0]), np.array([net_r, net_y + net_h, 0.0]), color=INK_BLACK, stroke_width=4.0)
    net_bot = Line(np.array([net_l, net_y, 0.0]), np.array([net_r, net_y, 0.0]), color=NET_COLOR, stroke_width=2.0)
    post_l = Line(np.array([net_l, net_y - 0.14, 0.0]), np.array([net_l, net_y + net_h + 0.08, 0.0]), color=INK_BLACK, stroke_width=4.5)
    post_r = Line(np.array([net_r, net_y - 0.14, 0.0]), np.array([net_r, net_y + net_h + 0.08, 0.0]), color=INK_BLACK, stroke_width=4.5)

    mesh = VGroup()
    for x in np.linspace(net_l + 0.34, net_r - 0.34, 16):
        mesh.add(Line(np.array([x, net_y, 0.0]), np.array([x, net_y + net_h, 0.0]), color=NET_COLOR, stroke_width=1.0, stroke_opacity=0.42))
    mesh.add(Line(np.array([net_l, net_y + net_h * 0.5, 0.0]), np.array([net_r, net_y + net_h * 0.5, 0.0]), color=NET_COLOR, stroke_width=1.0, stroke_opacity=0.42))

    return VGroup(
        surface, left_singles, right_singles,
        near_svc, far_svc, center_near, center_far,
        mesh, net_bot, net_top, post_l, post_r,
    )


def build_impact_burst(center: np.ndarray, progress: float, color: str = ACCENT_RED, max_radius: float = 1.05, n_rays: int = 10) -> VGroup:
    """Time-parameterized impact burst (progress in [0, 1]) synchronized to exact contact."""
    if progress <= 0.0 or progress >= 1.0:
        return VGroup()
    opacity = max(0.0, 1.0 - progress)
    r_cur = max_radius * (0.28 + 0.72 * math.sqrt(progress))
    burst = VGroup()
    burst.add(
        Circle(radius=r_cur * 0.52, color=color, stroke_width=4.2 * opacity, stroke_opacity=opacity).move_to(center)
    )
    for i in range(n_rays):
        ang = i * TAU / n_rays + 0.18
        d = np.array([math.cos(ang), math.sin(ang), 0.0])
        r1 = r_cur * (0.38 if i % 2 == 0 else 0.52)
        r2 = r_cur * (1.12 if i % 2 == 0 else 0.86)
        burst.add(Line(center + d * r1, center + d * r2, color=color, stroke_width=3.6 * opacity, stroke_opacity=opacity))
    return burst


def build_speed_lines(direction_vec: np.ndarray, origin_center: np.ndarray, opacity: float, color: str = INK_BLACK, n_lines: int = 9) -> VGroup:
    if opacity <= 0.01:
        return VGroup()
    d = direction_vec / (np.linalg.norm(direction_vec) + 1e-6)
    perp = np.array([-d[1], d[0], 0.0])
    lines = VGroup()
    for i in range(n_lines):
        off = (i - (n_lines - 1) / 2.0) * 0.40
        length = 1.45 + 0.55 * ((i * 7) % 3)
        shift = ((i * 3) % 5 - 2) * 0.30
        c = origin_center + perp * off + d * shift
        lines.add(
            Line(
                c - d * (length * 0.5),
                c + d * (length * 0.5),
                color=color,
                stroke_width=2.8,
                stroke_opacity=0.58 * opacity,
            )
        )
    return lines

"""
v3/objects.py — Upgraded V3 Badminton Objects (Mobile-Readable 9:16).

- BadmintonRacket: 4 clearly recognizable parts on vertical mobile screens:
  1. Handle (wrapped grip, thicker dark stroke)
  2. Shaft (slim carbon rod + T-joint throat)
  3. Head/Frame (distinctive rim in black or Player B's red accent)
  4. String bed (crisp 3x3 cross strings inside head)
- Shuttlecock: ~1.28x mobile-readable scale, black cork, red collar,
  tapered feathered skirt with 3 crisp ribs, always rendered ABOVE motion trail.
"""

import math
import numpy as np
from manim import Circle, DOWN, Ellipse, Line, Polygon, Text, VGroup, WHITE, BOLD

from v2.objects import build_court as _build_base_court, build_impact_burst, build_speed_lines
from v3 import ACCENT_RED, BG_COLOR, COURT_LINE, INK_BLACK, MONO_FONT, NET_COLOR

__all__ = [
    "build_badminton_racket_v3",
    "build_shuttlecock_v3",
    "build_court",
    "build_impact_burst",
    "build_speed_lines",
]


def build_court() -> VGroup:
    """Minimalist 9:16 badminton court with subtle embedded floor logo 'STICKMAN BADMINTON'."""
    base_court = _build_base_court()
    # Subtle broadcast-style court floor logo watermark (painted beneath players & net)
    logo_top = Text(
        "STICKMAN",
        font=MONO_FONT,
        font_size=26,
        color=NET_COLOR,
        weight=BOLD,
    ).set_opacity(0.16)
    logo_bot = Text(
        "BADMINTON",
        font=MONO_FONT,
        font_size=26,
        color=NET_COLOR,
        weight=BOLD,
    ).set_opacity(0.16)

    # Positioned cleanly on the near-court floor zone (like BWF/HSBC court decals)
    logo_group = VGroup(logo_top, logo_bot).arrange(DOWN, buff=0.08)
    logo_group.stretch(0.76, dim=1)  # Subtle perspective foreshortening to sit flat on court!
    logo_group.move_to(np.array([0.0, -3.75, 0.0]))

    # Insert logo right after court surface & court lines (index 7, before net mesh)
    return VGroup(*base_court[:7], logo_group, *base_court[7:])


def build_badminton_racket_v3(
    wrist_pos: np.ndarray,
    racket_dir: np.ndarray,
    scale: float = 1.0,
    accent_color: str | None = None,
    stroke_w: float = 5.2,
    bones=None,
) -> VGroup:
    """4-part minimalist badminton racket locked to wrist_pos."""
    d = racket_dir / (np.linalg.norm(racket_dir) + 1e-6)
    perp = np.array([-d[1], d[0], 0.0])
    s = scale

    handle_len = (bones.racket_handle if bones else 0.16) * s
    shaft_len = (bones.racket_shaft if bones else 0.28) * s
    head_h = (bones.racket_head_h if bones else 0.42) * s
    head_w = (bones.racket_head_w if bones else 0.30) * s

    # 1. Handle (distinct wrapped grip anchored at wrist)
    handle_start = wrist_pos - d * (0.04 * s)
    handle_end = wrist_pos + d * handle_len
    handle = Line(handle_start, handle_end, color=INK_BLACK, stroke_width=stroke_w * 1.35)
    # Grip cap ring
    cap = Line(
        handle_start - perp * (0.032 * s),
        handle_start + perp * (0.032 * s),
        color=accent_color if accent_color else INK_BLACK,
        stroke_width=stroke_w * 0.75,
    )

    # 2. Shaft + T-joint throat
    throat_pt = handle_end + d * shaft_len
    shaft = Line(handle_end, throat_pt, color=INK_BLACK, stroke_width=stroke_w * 0.52)
    t_left = Line(throat_pt, throat_pt + d * (0.075 * s) - perp * (0.055 * s), color=INK_BLACK, stroke_width=stroke_w * 0.48)
    t_right = Line(throat_pt, throat_pt + d * (0.075 * s) + perp * (0.055 * s), color=INK_BLACK, stroke_width=stroke_w * 0.48)

    # 3. Head/Frame
    head_center = throat_pt + d * (head_h * 0.52)
    angle_rad = math.atan2(d[1], d[0]) - math.pi / 2.0
    rim_color = accent_color if accent_color else INK_BLACK

    frame = Ellipse(
        width=head_w,
        height=head_h,
        color=rim_color,
        stroke_width=stroke_w * 0.74,
        fill_color=BG_COLOR,
        fill_opacity=0.35,
    )
    frame.rotate(angle_rad)
    frame.move_to(head_center)

    # 4. Crisp 3x3 string bed (clearly readable on mobile 9:16)
    strings = VGroup()
    for frac in (-0.30, 0.0, 0.30):
        chord_factor = math.sqrt(max(0.05, 1.0 - (frac * 2.0) ** 2))
        half_len = head_h * 0.45 * chord_factor
        c_lon = head_center + perp * (frac * head_w)
        strings.add(Line(c_lon - d * half_len, c_lon + d * half_len, color=INK_BLACK, stroke_width=1.25, stroke_opacity=0.48))

        half_w = head_w * 0.45 * chord_factor
        c_lat = head_center + d * (frac * head_h)
        strings.add(Line(c_lat - perp * half_w, c_lat + perp * half_w, color=INK_BLACK, stroke_width=1.25, stroke_opacity=0.48))

    return VGroup(strings, t_left, t_right, shaft, handle, cap, frame)


def build_shuttlecock_v3(pos: np.ndarray, vel_vec: np.ndarray | None = None, scale: float = 1.28) -> VGroup:
    """High-visibility mobile-readable badminton shuttlecock."""
    s = scale
    cork = Circle(radius=0.082 * s, color=INK_BLACK, fill_color=INK_BLACK, fill_opacity=1.0, stroke_width=1.6)
    collar = Line(
        np.array([-0.078 * s, 0.048 * s, 0.0]),
        np.array([0.078 * s, 0.048 * s, 0.0]),
        color=ACCENT_RED,
        stroke_width=2.6 * s,
    )
    skirt = Polygon(
        np.array([-0.070 * s, 0.048 * s, 0.0]),
        np.array([-0.165 * s, 0.285 * s, 0.0]),
        np.array([0.165 * s, 0.285 * s, 0.0]),
        np.array([0.070 * s, 0.048 * s, 0.0]),
        color=INK_BLACK,
        stroke_width=2.4,
        fill_color=WHITE,
        fill_opacity=0.98,
    )
    rib_l = Line(np.array([-0.035 * s, 0.052 * s, 0.0]), np.array([-0.085 * s, 0.28 * s, 0.0]), color=INK_BLACK, stroke_width=1.35, stroke_opacity=0.72)
    rib_c = Line(np.array([0.0, 0.052 * s, 0.0]), np.array([0.0, 0.28 * s, 0.0]), color=INK_BLACK, stroke_width=1.2, stroke_opacity=0.65)
    rib_r = Line(np.array([0.035 * s, 0.052 * s, 0.0]), np.array([0.085 * s, 0.28 * s, 0.0]), color=INK_BLACK, stroke_width=1.35, stroke_opacity=0.72)

    shuttle = VGroup(skirt, rib_l, rib_c, rib_r, collar, cork)
    if vel_vec is not None and np.linalg.norm(vel_vec[:2]) > 1e-4:
        ang = math.atan2(vel_vec[1], vel_vec[0]) + math.pi / 2.0
        shuttle.rotate(ang, about_point=np.zeros(3))
    shuttle.move_to(pos)
    return shuttle

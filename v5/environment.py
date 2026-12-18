"""
v5/environment.py — Minimalist Vector Pro Badminton Court (Reference-Matched).

Features:
  - Clean Royal Stadium Blue arena background with subtle upper depth band
  - Crisp White/Light-Gray angled perimeter A-boards (back & sides)
  - Minimalist Umpire High-Chair on the left of the net (gray body + yellow rails + dark seat)
  - Classic Emerald Green BWF badminton court with sharp white regulation lines
  - Iconic Yellow net posts + weighted bases + crisp dark-mesh net with white top tape
  - Subtle real-tournament-style floor logo ('STICKMAN BADMINTON') placed cleanly in the center court
"""

import math
import numpy as np
from manim import Circle, DOWN, Ellipse, Line, Polygon, Rectangle, RoundedRectangle, Text, VGroup, BOLD

from v5.advertising import build_courtside_advertising, build_stadium_branding
from v5.theme import PALETTE


def build_stadium_background() -> VGroup:
    """
    P1 — True Multi-Tier Indoor Badminton Arena:
      - 3 stepped spectator stand tiers with horizontal seat rows & aisle depth
      - Overhead LED ceiling truss & light fixtures + soft translucent spotlight cones
      - Crisp minimalist white/gray perimeter A-boards (back & angled sides)
    """
    p = PALETTE
    bg = VGroup()

    # 1. Oversized Royal Blue arena wall
    wall = Rectangle(width=16.0, height=22.0, fill_color=p.arena_wall, fill_opacity=1.0, stroke_width=0)
    bg.add(wall)

    # 2. 3 Stepped Spectator Stand Tiers (y in [5.95, 9.55]) with clean seat rows & aisles
    tiers = [
        (8.90, 1.30, "#052C54", "#07396B"),  # Top tier (darkest, farthest)
        (7.70, 1.15, "#073B70", "#0A4B8C"),  # Mid tier
        (6.55, 1.15, "#0A4C8F", "#0D5DAB"),  # Lower tier (closest to court)
    ]
    for cy, h, fill_c, bench_c in tiers:
        bg.add(Rectangle(width=15.0, height=h, fill_color=fill_c, fill_opacity=1.0, stroke_width=0).move_to(np.array([0.0, cy, 0.0])))
        # Subtle seat-row bench lines inside each tier
        for dy in (-h * 0.25, h * 0.15):
            bg.add(Line(np.array([-7.2, cy + dy, 0.0]), np.array([7.2, cy + dy, 0.0]), color=bench_c, stroke_width=3.0, stroke_opacity=0.65))
        # Tier divider parapet
        bg.add(Line(np.array([-7.2, cy - h * 0.5, 0.0]), np.array([7.2, cy - h * 0.5, 0.0]), color="#041F3D", stroke_width=2.2))

    # Subtle vertical stadium stair aisles for architectural perspective
    for ax in (-3.2, 3.2):
        bg.add(Polygon(
            np.array([ax - 0.14, 5.98, 0.0]), np.array([ax + 0.14, 5.98, 0.0]),
            np.array([ax * 1.12 + 0.18, 9.55, 0.0]), np.array([ax * 1.12 - 0.18, 9.55, 0.0]),
            fill_color="#042242", fill_opacity=0.45, stroke_width=0,
        ))

    # 3. Subordinate Tournament Stadium Branding (Mid-Tier Fascia Ribbon + Overhead Match Info)
    bg.add(build_stadium_branding())

    # 4. Overhead Ceiling Lighting Truss + 4 LED Fixtures + Soft Spotlight Cones
    truss = Line(np.array([-6.5, 9.38, 0.0]), np.array([6.5, 9.38, 0.0]), color="#1E3A5F", stroke_width=5.0)
    bg.add(truss)
    for lx in (-2.7, -0.9, 0.9, 2.7):
        lamp = RoundedRectangle(corner_radius=0.04, width=0.68, height=0.13, fill_color=p.light_fixture, fill_opacity=0.92, stroke_width=0).move_to(np.array([lx, 9.32, 0.0]))
        cone = Polygon(
            np.array([lx - 0.28, 9.24, 0.0]), np.array([lx + 0.28, 9.24, 0.0]),
            np.array([lx * 1.15 + 1.25, 0.2, 0.0]), np.array([lx * 1.15 - 1.25, 0.2, 0.0]),
            fill_color=p.spotlight_beam, fill_opacity=0.042, stroke_width=0,
        )
        bg.add(cone, lamp)

    return bg


def build_reactive_crowd(t_sim: float = 0.0, excitement_times: tuple[float, ...] = (13.85, 17.65, 21.65, 22.65)) -> VGroup:
    """
    P1 — Minimalist Spectator Silhouettes seated across the 3 stadium tiers.
    Subtle idle presence during normal rally; gently bobs in excitement for ~1.4s
    after key climax moments (Smash, Dive Save, Point Won) without distracting from gameplay.
    """
    p = PALETTE
    # Compute smooth excitement level in [0, 1]
    excite = 0.0
    for te in excitement_times:
        dt = t_sim - te
        if 0.12 <= dt <= 1.55:
            excite = max(excite, math.sin(math.pi * (dt - 0.12) / 1.43))

    crowd = VGroup()
    rows = [
        (6.48, 0.135, 15, p.crowd_mid, 0.72),
        (7.62, 0.118, 17, p.crowd_dark, 0.58),
        (8.75, 0.102, 19, p.crowd_dark, 0.40),
    ]
    for r_i, (ry, hr, cnt, col, op) in enumerate(rows):
        for i, x in enumerate(np.linspace(-5.4, 5.4, cnt)):
            # Skip aisle gaps
            if abs(abs(x) - 3.2) < 0.26:
                continue
            base_dy = ((i * 7 + r_i * 3) % 5 - 2) * 0.03
            # Organic desynchronized bob during climax moments
            bob = excite * 0.11 * abs(math.sin(t_sim * 7.5 + i * 0.9 + r_i * 1.7))
            y = ry + base_dy + bob
            shoulders = Ellipse(width=hr * 2.9, height=hr * 1.85, fill_color=col, fill_opacity=op, stroke_width=0).move_to(np.array([x, y - hr * 1.1, 0.0]))
            head = Circle(radius=hr, fill_color=col, fill_opacity=op, stroke_width=0).move_to(np.array([x, y, 0.0]))
            crowd.add(shoulders, head)
    return crowd


def _build_umpire_chair() -> VGroup:
    """Minimalist tournament umpire high-chair on the left of the net (matching reference)."""
    p = PALETTE
    # Gray trapezoidal stand body
    body = Polygon(
        np.array([-4.35, 0.35, 0.0]),
        np.array([-3.78, 0.35, 0.0]),
        np.array([-3.92, 1.72, 0.0]),
        np.array([-4.18, 1.72, 0.0]),
        fill_color=p.umpire_body, fill_opacity=1.0, stroke_color=p.umpire_shade, stroke_width=1.5,
    )
    # Yellow ladder rails & rungs on right edge of chair
    rail = Line(np.array([-3.92, 1.72, 0.0]), np.array([-3.70, 0.35, 0.0]), color=p.net_post, stroke_width=3.2)
    rungs = VGroup(*[
        Line(
            np.array([-3.88 + i * 0.045, 1.45 - i * 0.28, 0.0]),
            np.array([-3.76 + i * 0.045, 1.45 - i * 0.28, 0.0]),
            color=p.net_post, stroke_width=2.2,
        )
        for i in range(4)
    ])
    # Dark umpire seat backrest
    seat = Polygon(
        np.array([-4.16, 1.72, 0.0]), np.array([-3.96, 1.72, 0.0]),
        np.array([-4.04, 2.02, 0.0]), np.array([-4.22, 2.02, 0.0]),
        fill_color=p.umpire_seat, fill_opacity=1.0, stroke_width=0,
    )
    return VGroup(body, seat, rail, rungs)


def build_pro_court() -> tuple[VGroup, VGroup]:
    """Emerald Green BWF Court + crisp white lines + real-court center logo + yellow-post net."""
    p = PALETTE

    # Outer Green Mat Surround (trapezoid extending beyond baselines & sidelines, matching reference)
    s_bl = np.array([-4.70, -6.50, 0.0])
    s_br = np.array([4.70, -6.50, 0.0])
    s_tr = np.array([3.20, 5.38, 0.0])
    s_tl = np.array([-3.20, 5.38, 0.0])
    surround = Polygon(s_bl, s_br, s_tr, s_tl, fill_color=p.court_surround, fill_opacity=1.0, stroke_width=0)

    # Active Emerald Green Court Surface
    bl = np.array([-3.65, -5.55, 0.0])
    br = np.array([3.65, -5.55, 0.0])
    tr = np.array([2.65, 5.15, 0.0])
    tl = np.array([-2.65, 5.15, 0.0])
    surface = Polygon(bl, br, tr, tl, fill_color=p.court_surface, fill_opacity=1.0, stroke_color=p.court_line, stroke_width=3.2)

    # Subtle brighter inner playing sheen + ultra-subtle PVC mat seam texture (P2)
    inner_sheen = Polygon(
        np.array([-3.05, -4.85, 0.0]), np.array([3.05, -4.85, 0.0]),
        np.array([2.20, 4.55, 0.0]), np.array([-2.20, 4.55, 0.0]),
        fill_color=p.court_inner_sheen, fill_opacity=0.52, stroke_width=0,
    )
    # Soft overhead spotlight pool on center court (adds depth without washing out contrast)
    spot_pool = Ellipse(
        width=6.2, height=7.4,
        fill_color="#FFFFFF", fill_opacity=0.045, stroke_width=0,
    ).move_to(np.array([0.0, -0.3, 0.0]))
    # Ultra-subtle matte court-mat longitudinal seams (like real Yonex PVC rolls)
    mat_texture = VGroup(*[
        Line(
            np.array([xb, -5.55, 0.0]), np.array([xb * 0.725, 5.15, 0.0]),
            color="#0B5E30", stroke_width=1.4, stroke_opacity=0.14,
        )
        for xb in (-1.8, -0.9, 0.9, 1.8)
    ])

    # Crisp White Regulation Lines
    left_singles = Line(np.array([-3.05, -5.55, 0.0]), np.array([-2.20, 5.15, 0.0]), color=p.court_line, stroke_width=2.5)
    right_singles = Line(np.array([3.05, -5.55, 0.0]), np.array([2.20, 5.15, 0.0]), color=p.court_line, stroke_width=2.5)
    near_dbl_back = Line(np.array([-3.58, -4.85, 0.0]), np.array([3.58, -4.85, 0.0]), color=p.court_line, stroke_width=2.3)
    far_dbl_back = Line(np.array([-2.72, 4.55, 0.0]), np.array([2.72, 4.55, 0.0]), color=p.court_line, stroke_width=2.3)
    near_svc = Line(np.array([-3.40, -1.60, 0.0]), np.array([3.40, -1.60, 0.0]), color=p.court_line, stroke_width=2.5)
    far_svc = Line(np.array([-2.92, 2.20, 0.0]), np.array([2.92, 2.20, 0.0]), color=p.court_line, stroke_width=2.5)
    center_near = Line(np.array([0.0, -5.55, 0.0]), np.array([0.0, -1.60, 0.0]), color=p.court_line, stroke_width=2.3)
    center_far = Line(np.array([0.0, 2.20, 0.0]), np.array([0.0, 5.15, 0.0]), color=p.court_line, stroke_width=2.3)

    # Real-Tournament-Style Embedded Floor Logos (positioned cleanly between the two halves / service zones!)
    # 1. Center-court subtle logo right in the front-service zone between net & service line
    logo_mid = Text("STICKMAN BADMINTON", font=p.mono_font, font_size=22, color=p.court_logo, weight=BOLD)
    logo_mid.set_opacity(0.18).stretch(0.72, dim=1).move_to(np.array([0.0, -0.68, 0.0]))

    # 2. Subtle mirrored court decal on the far side (like real HSBC / YONEX BWF courts!)
    logo_far = Text("STICKMAN BADMINTON", font=p.mono_font, font_size=18, color=p.court_logo, weight=BOLD)
    logo_far.set_opacity(0.14).stretch(0.68, dim=1).move_to(np.array([0.0, 1.55, 0.0]))

    # Courtside perimeter advertising enclosure (grounded on apron, strictly behind net & players)
    courtside_ads = build_courtside_advertising()

    floor_layer = VGroup(
        surround, surface, inner_sheen, mat_texture, spot_pool,
        left_singles, right_singles, near_dbl_back, far_dbl_back,
        near_svc, far_svc, center_near, center_far,
        logo_mid, logo_far,
        courtside_ads,
    )

    # Midground Net with Iconic Yellow Posts + Weighted Yellow Bases + Umpire Chair
    net_y = 0.35
    net_h = 0.62
    net_l, net_r = -3.42, 3.42

    net_shadow = Line(np.array([net_l, net_y - 0.07, 0.0]), np.array([net_r, net_y - 0.07, 0.0]), color=p.court_shadow, stroke_width=7.0, stroke_opacity=0.25)
    mesh = VGroup()
    for x in np.linspace(net_l + 0.18, net_r - 0.18, 28):
        mesh.add(Line(np.array([x, net_y, 0.0]), np.array([x, net_y + net_h, 0.0]), color=p.net_mesh, stroke_width=0.95, stroke_opacity=0.45))
    for y_m in np.linspace(net_y + 0.12, net_y + net_h - 0.10, 4):
        mesh.add(Line(np.array([net_l, y_m, 0.0]), np.array([net_r, y_m, 0.0]), color=p.net_mesh, stroke_width=0.95, stroke_opacity=0.45))

    net_top = Line(np.array([net_l - 0.04, net_y + net_h, 0.0]), np.array([net_r + 0.04, net_y + net_h, 0.0]), color=p.net_tape, stroke_width=5.2)

    # Iconic Yellow Net Posts & Weighted Bases (matching reference!)
    post_l = Line(np.array([net_l, net_y - 0.16, 0.0]), np.array([net_l, net_y + net_h + 0.04, 0.0]), color=p.net_post, stroke_width=5.5)
    post_r = Line(np.array([net_r, net_y - 0.16, 0.0]), np.array([net_r, net_y + net_h + 0.04, 0.0]), color=p.net_post, stroke_width=5.5)
    base_l = RoundedRectangle(corner_radius=0.04, width=0.38, height=0.20, fill_color=p.net_post, fill_opacity=1.0, stroke_color=p.net_post_shade, stroke_width=1.4).move_to(np.array([net_l - 0.14, net_y - 0.18, 0.0]))
    base_r = RoundedRectangle(corner_radius=0.04, width=0.38, height=0.20, fill_color=p.net_post, fill_opacity=1.0, stroke_color=p.net_post_shade, stroke_width=1.4).move_to(np.array([net_r + 0.14, net_y - 0.18, 0.0]))

    umpire = _build_umpire_chair()
    net_layer = VGroup(umpire, net_shadow, mesh, net_top, base_l, base_r, post_l, post_r)
    return floor_layer, net_layer


def build_stadium_environment() -> VGroup:
    bg = build_stadium_background()
    floor_layer, net_layer = build_pro_court()
    return VGroup(bg, floor_layer, net_layer)

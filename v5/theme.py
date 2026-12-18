"""
v5/theme.py — Centralized Color Design System for Stickman Badminton V5.0
(Minimalist Pro Vector Court matching the user's reference style).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class V5Palette:
    # Royal Stadium Blue Arena Background (matching reference)
    arena_wall: str = "#094A8A"
    arena_upper: str = "#063A70"
    light_fixture: str = "#E0F2FE"
    spotlight_beam: str = "#FFFFFF"

    # Subtle Minimalist Stands & Clean White A-Boards
    stand_tier_1: str = "#073E76"
    stand_tier_2: str = "#094A8A"
    stand_tier_3: str = "#0B58A3"
    crowd_dark: str = "#0E62B5"
    crowd_mid: str = "#126CC4"
    aboard_light: str = "#F8FAFC"
    aboard_shade: str = "#CBD5E1"
    aboard_border: str = "#94A3B8"
    aboard_text: str = "#475569"

    # Classic BWF Emerald Green Court
    court_surround: str = "#118242"
    court_surface: str = "#179B50"
    court_inner_sheen: str = "#1BA657"
    court_line: str = "#FFFFFF"
    court_logo: str = "#FFFFFF"
    court_shadow: str = "#074220"

    # Iconic Yellow Net Posts & Umpire Chair Accents
    net_tape: str = "#FFFFFF"
    net_mesh: str = "#0F172A"
    net_post: str = "#FACC15"        # Classic BWF yellow net posts & weighted bases
    net_post_shade: str = "#CA8A04"
    umpire_body: str = "#E2E8F0"
    umpire_shade: str = "#94A3B8"
    umpire_seat: str = "#1E293B"

    # High-Contrast Minimalist Stickmen & Teams on Emerald Court
    stick_ink: str = "#FFFFFF"
    stick_head_fill: str = "#0F172A"
    team_a_accent: str = "#FF4D5A"   # Near Team A — Coral Red
    team_b_accent: str = "#38BDF8"   # Far Team B  — Electric Sky Blue

    # Shuttlecock & Controlled VFX
    shuttle_feather: str = "#FFFFFF"
    shuttle_outline: str = "#0F172A"
    shuttle_cork: str = "#FACC15"
    vfx_smash: str = "#FF4D5A"
    vfx_gold: str = "#FACC15"
    vfx_trail_soft: str = "#F8FAFC"

    # Typography
    mono_font: str = "DejaVu Sans Mono"
    ui_text_light: str = "#FFFFFF"
    ui_pill_dark: str = "#0F172A"


PALETTE = V5Palette()

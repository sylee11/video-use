"""
v5/advertising.py — Centralized, Perspective-Accurate Courtside & Stadium Advertising System.

Separates all tournament branding, brand definitions, and panel layout configuration
from the court geometry renderer (v5/environment.py).

Design Principles:
  - Cohesive BWF-style navy/slate/gold palette that NEVER competes with Team Red (#FF4D5A),
    Team Sky Blue (#38BDF8), Emerald Court (#179B50), or the white-gold shuttlecock.
  - Strictly grounded on the court apron with contact shadows (zero floating panels).
  - Exact perspective rail math aligned to the V5 court trapezoid so panels stay spatially
    locked during camera zoom, pan, and shake.
"""

from dataclasses import dataclass, field
import math
import numpy as np
from manim import (
    BOLD,
    Line,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
)

from v5.theme import PALETTE


# ─────────────────────────────────────────────────────────────────────────────
# 1. BRAND IDENTITY CATALOG (Fictional, Clean Vector Tournament Brands)
# ─────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class BrandSpec:
    name: str
    short_code: str
    bg_color: str
    accent_color: str
    text_color: str = "#E2E8F0"
    border_color: str = "#1E3A5F"


BRANDS: dict[str, BrandSpec] = {
    "badminton_pro": BrandSpec(
        name="BADMINTON PRO",
        short_code="BP",
        bg_color="#0B2545",
        accent_color="#EAB308",
        text_color="#F1F5F9",
        border_color="#1E3F6B",
    ),
    "smash_arena": BrandSpec(
        name="SMASH ARENA",
        short_code="SA",
        bg_color="#112D4E",
        accent_color="#60A5FA",
        text_color="#F1F5F9",
        border_color="#234975",
    ),
    "court_master": BrandSpec(
        name="COURT MASTER",
        short_code="CM",
        bg_color="#0D3347",
        accent_color="#34D399",
        text_color="#F1F5F9",
        border_color="#1B506B",
    ),
    "rally_sports": BrandSpec(
        name="RALLY SPORTS",
        short_code="RS",
        bg_color="#16243B",
        accent_color="#F59E0B",
        text_color="#F1F5F9",
        border_color="#2A3E5E",
    ),
}


# ─────────────────────────────────────────────────────────────────────────────
# 2. COURT PERSPECTIVE GEOMETRY (Matches v5/environment.py Trapezoid)
# ─────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class CourtPerspective:
    """Exact perspective rails derived from the V5 court & surround trapezoid."""
    y_near_mat: float = -6.50
    y_far_mat: float = 5.38
    x_near_rail: float = 4.22   # Sideline board base X at y = -6.50 (inside 4.50 frame edge)
    x_far_rail: float = 3.22    # Sideline board base X at y = +5.38 (flush with mat edge)

    def rail_x(self, y: float) -> float:
        """Unsigned X coordinate of the sideline advertising rail at height y."""
        u = (y - self.y_near_mat) / (self.y_far_mat - self.y_near_mat)
        return self.x_near_rail + (self.x_far_rail - self.x_near_rail) * u

    def depth_scale(self, y: float) -> float:
        """Perspective size factor: 1.0 at near baseline, ~0.72 at far baseline."""
        u = (y - self.y_near_mat) / (self.y_far_mat - self.y_near_mat)
        return 1.0 - 0.28 * max(0.0, min(1.0, u))


COURT_PERSP = CourtPerspective()


# ─────────────────────────────────────────────────────────────────────────────
# 3. CENTRALIZED ADVERTISING PANEL CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class BaselinePanelConfig:
    x_start: float
    x_end: float
    y_base: float
    height: float
    brand_key: str
    font_size: float = 13.0
    is_near: bool = False
    visible: bool = True


@dataclass(frozen=True)
class SidelinePanelConfig:
    side: int            # -1 = left, +1 = right
    y_start: float
    y_end: float
    board_width: float   # Outward projected face thickness
    brand_key: str
    font_size: float = 11.5
    visible: bool = True


@dataclass(frozen=True)
class CornerPanelConfig:
    corner: str          # "FL", "FR", "NL", "NR"
    brand_key: str
    visible: bool = True


@dataclass(frozen=True)
class AdvertisingLayoutConfig:
    far_baseline: tuple[BaselinePanelConfig, ...] = field(default_factory=lambda: (
        BaselinePanelConfig(-2.78, -0.94, 5.40, 0.44, "smash_arena",   font_size=12.5),
        BaselinePanelConfig(-0.92,  0.92, 5.40, 0.44, "badminton_pro", font_size=12.5),
        BaselinePanelConfig( 0.94,  2.78, 5.40, 0.44, "rally_sports",  font_size=12.5),
    ))
    near_baseline: tuple[BaselinePanelConfig, ...] = field(default_factory=lambda: (
        BaselinePanelConfig(-3.84, -1.30, -6.98, 0.44, "court_master",  font_size=14.0, is_near=True),
        BaselinePanelConfig(-1.26,  1.26, -6.98, 0.44, "badminton_pro", font_size=14.0, is_near=True),
        BaselinePanelConfig( 1.30,  3.84, -6.98, 0.44, "smash_arena",   font_size=14.0, is_near=True),
    ))
    sidelines: tuple[SidelinePanelConfig, ...] = field(default_factory=lambda: (
        # Left Sideline (clean gap at y in [-0.62, 2.15] for yellow net post + umpire high-chair)
        SidelinePanelConfig(-1, -5.45, -3.12, 0.36, "rally_sports",  font_size=12.0),
        SidelinePanelConfig(-1, -3.02, -0.68, 0.34, "court_master",  font_size=11.5),
        SidelinePanelConfig(-1,  2.18,  3.56, 0.30, "smash_arena",   font_size=10.0),
        SidelinePanelConfig(-1,  3.64,  5.02, 0.28, "badminton_pro", font_size=9.5),
        # Right Sideline (clean gap at y in [-0.62, 1.15] for yellow net post & weighted base)
        SidelinePanelConfig(+1, -5.45, -3.12, 0.36, "badminton_pro", font_size=12.0),
        SidelinePanelConfig(+1, -3.02, -0.68, 0.34, "smash_arena",   font_size=11.5),
        SidelinePanelConfig(+1,  1.20,  3.06, 0.30, "court_master",  font_size=10.5),
        SidelinePanelConfig(+1,  3.14,  5.02, 0.28, "rally_sports",  font_size=10.0),
    ))
    corners: tuple[CornerPanelConfig, ...] = field(default_factory=lambda: (
        CornerPanelConfig("FL", "badminton_pro"),
        CornerPanelConfig("FR", "smash_arena"),
        CornerPanelConfig("NL", "court_master"),
        CornerPanelConfig("NR", "rally_sports"),
    ))
    show_stadium_fascia: bool = True
    show_arena_scoreboard: bool = True


DEFAULT_AD_LAYOUT = AdvertisingLayoutConfig()


# ─────────────────────────────────────────────────────────────────────────────
# 4. REUSABLE PANEL RENDERERS
# ─────────────────────────────────────────────────────────────────────────────
def _render_baseline_panel(cfg: BaselinePanelConfig) -> VGroup:
    """Grounded horizontal LED courtside board behind far or near baseline."""
    if not cfg.visible:
        return VGroup()
    b = BRANDS[cfg.brand_key]
    p = PALETTE
    w = cfg.x_end - cfg.x_start
    h = cfg.height
    cx = 0.5 * (cfg.x_start + cfg.x_end)
    cy = cfg.y_base + h * 0.5

    grp = VGroup()

    # Ground contact shadow so board sits solidly on the arena floor (never floats)
    shadow = Rectangle(
        width=w + 0.04, height=0.08,
        fill_color="#021224", fill_opacity=0.55, stroke_width=0,
    ).move_to(np.array([cx, cfg.y_base - 0.02, 0.0]))
    grp.add(shadow)

    # Outer structural casing + face
    body = Rectangle(
        width=w, height=h,
        fill_color=b.bg_color, fill_opacity=0.96,
        stroke_color=b.border_color, stroke_width=1.4,
    ).move_to(np.array([cx, cy, 0.0]))
    grp.add(body)

    # Top metallic LED rim / bevel for physical depth
    top_rim = Line(
        np.array([cfg.x_start, cfg.y_base + h, 0.0]),
        np.array([cfg.x_end, cfg.y_base + h, 0.0]),
        color="#335882", stroke_width=2.0,
    )
    grp.add(top_rim)

    # Left & bottom subtle brand accent stripe
    accent_bar = Rectangle(
        width=0.07, height=h - 0.12,
        fill_color=b.accent_color, fill_opacity=0.90, stroke_width=0,
    ).move_to(np.array([cfg.x_start + 0.11, cy, 0.0]))
    bottom_accent = Line(
        np.array([cfg.x_start + 0.03, cfg.y_base + 0.03, 0.0]),
        np.array([cfg.x_end - 0.03, cfg.y_base + 0.03, 0.0]),
        color=b.accent_color, stroke_width=1.6, stroke_opacity=0.75,
    )
    grp.add(accent_bar, bottom_accent)

    # Crisp brand typography scaled to fit cleanly inside the panel
    lbl = Text(b.name, font=p.mono_font, font_size=cfg.font_size, color=b.text_color, weight=BOLD)
    max_tw = w - 0.34
    if lbl.width > max_tw:
        lbl.scale(max_tw / lbl.width)
    lbl.move_to(np.array([cx + 0.05, cy + 0.01, 0.0]))
    grp.add(lbl)
    return grp


def _render_sideline_panel(cfg: SidelinePanelConfig, persp: CourtPerspective = COURT_PERSP) -> VGroup:
    """Perspective-aligned low sideline A-board seated along the court perimeter rail."""
    if not cfg.visible:
        return VGroup()
    b = BRANDS[cfg.brand_key]
    p = PALETTE
    s = cfg.side  # -1 left, +1 right

    x0_in = s * persp.rail_x(cfg.y_start)
    x1_in = s * persp.rail_x(cfg.y_end)
    w0 = cfg.board_width * persp.depth_scale(cfg.y_start)
    w1 = cfg.board_width * persp.depth_scale(cfg.y_end)

    # Ground edge (inner) and angled top-outer edge (gives real A-board perspective face)
    p0_in = np.array([x0_in, cfg.y_start, 0.0])
    p1_in = np.array([x1_in, cfg.y_end, 0.0])
    p1_out = np.array([x1_in + s * w1, cfg.y_end + 0.08, 0.0])
    p0_out = np.array([x0_in + s * w0, cfg.y_start + 0.08, 0.0])

    grp = VGroup()

    # Ground contact shadow tucked along the inner base edge
    sh_off = -s * 0.07
    shadow = Polygon(
        p0_in, p1_in,
        np.array([x1_in + sh_off, cfg.y_end, 0.0]),
        np.array([x0_in + sh_off, cfg.y_start, 0.0]),
        fill_color="#042914", fill_opacity=0.45, stroke_width=0,
    )
    grp.add(shadow)

    # Angled A-board main face
    face = Polygon(
        p0_in, p1_in, p1_out, p0_out,
        fill_color=b.bg_color, fill_opacity=0.95,
        stroke_color=b.border_color, stroke_width=1.3,
    )
    grp.add(face)

    # Accent stripe along the inner bottom lip of the A-board
    accent_edge = Line(
        p0_in + np.array([s * 0.03, 0.02, 0.0]),
        p1_in + np.array([s * 0.03, -0.02, 0.0]),
        color=b.accent_color, stroke_width=2.2, stroke_opacity=0.85,
    )
    # Top bevel highlight along outer edge
    top_bevel = Line(p0_out, p1_out, color="#335882", stroke_width=1.6)
    grp.add(accent_edge, top_bevel)

    # Perspective-aligned rotated brand typography along the board centerline
    mid_in = 0.5 * (p0_in + p1_in)
    mid_out = 0.5 * (p0_out + p1_out)
    center = 0.5 * (mid_in + mid_out)
    vec = p1_in - p0_in
    seg_len = float(np.linalg.norm(vec[:2]))
    angle = math.atan2(vec[1], vec[0])
    # Flip text on right side so it reads naturally top-to-bottom / facing court
    if s > 0:
        angle += math.pi

    lbl = Text(b.name, font=p.mono_font, font_size=cfg.font_size, color=b.text_color, weight=BOLD)
    max_tw = max(0.6, seg_len - 0.34)
    if lbl.width > max_tw:
        lbl.scale(max_tw / lbl.width)
    # Slight perspective foreshortening across board width
    lbl.stretch(0.84, dim=1)
    lbl.rotate(angle)
    lbl.move_to(center)
    grp.add(lbl)
    return grp


def _render_corner_panel(cfg: CornerPanelConfig, persp: CourtPerspective = COURT_PERSP) -> VGroup:
    """Compact beveled 45-degree corner branding board bridging baseline & sideline."""
    if not cfg.visible:
        return VGroup()
    b = BRANDS[cfg.brand_key]
    p = PALETTE

    if cfg.corner == "FL":
        pts = [
            np.array([-3.22, 5.08, 0.0]),
            np.array([-2.82, 5.40, 0.0]),
            np.array([-2.82, 5.82, 0.0]),
            np.array([-3.46, 5.20, 0.0]),
        ]
        rot = math.radians(38)
        fsize = 10.5
    elif cfg.corner == "FR":
        pts = [
            np.array([3.22, 5.08, 0.0]),
            np.array([2.82, 5.40, 0.0]),
            np.array([2.82, 5.82, 0.0]),
            np.array([3.46, 5.20, 0.0]),
        ]
        rot = math.radians(-38)
        fsize = 10.5
    elif cfg.corner == "NL":
        pts = [
            np.array([-4.13, -5.54, 0.0]),
            np.array([-3.88, -6.54, 0.0]),
            np.array([-3.88, -6.98, 0.0]),
            np.array([-4.46, -5.50, 0.0]),
        ]
        rot = math.radians(-68)
        fsize = 11.5
    else:  # "NR"
        pts = [
            np.array([4.13, -5.54, 0.0]),
            np.array([3.88, -6.54, 0.0]),
            np.array([3.88, -6.98, 0.0]),
            np.array([4.46, -5.50, 0.0]),
        ]
        rot = math.radians(68)
        fsize = 11.5

    grp = VGroup()
    poly = Polygon(
        *pts,
        fill_color=b.bg_color, fill_opacity=0.95,
        stroke_color=b.border_color, stroke_width=1.3,
    )
    accent = Line(pts[0], pts[1], color=b.accent_color, stroke_width=2.4, stroke_opacity=0.88)
    center = sum(pts) / 4.0
    code = Text(b.short_code, font=p.mono_font, font_size=fsize, color=b.accent_color, weight=BOLD)
    code.rotate(rot).move_to(center)
    grp.add(poly, accent, code)
    return grp


# ─────────────────────────────────────────────────────────────────────────────
# 5. PUBLIC BUILDERS
# ─────────────────────────────────────────────────────────────────────────────
def build_courtside_advertising(layout: AdvertisingLayoutConfig = DEFAULT_AD_LAYOUT) -> VGroup:
    """
    Complete courtside perimeter advertising enclosure:
      - Far & Near Baseline LED panels
      - Left & Right perspective Sideline A-board panels
      - Four-Corner beveled branding connectors
    """
    ads = VGroup()
    for cfg in layout.far_baseline:
        ads.add(_render_baseline_panel(cfg))
    for cfg in layout.sidelines:
        ads.add(_render_sideline_panel(cfg))
    for cfg in layout.corners:
        ads.add(_render_corner_panel(cfg))
    for cfg in layout.near_baseline:
        ads.add(_render_baseline_panel(cfg))
    return ads


def build_stadium_branding(layout: AdvertisingLayoutConfig = DEFAULT_AD_LAYOUT) -> VGroup:
    """
    Subordinate upper-stadium tournament identity:
      - Mid-tier fascia ribbon banner along Tier-2 parapet (y = 7.12)
      - Subtle overhead match info scoreboard under ceiling truss (y = 8.95)
    """
    p = PALETTE
    grp = VGroup()

    if layout.show_stadium_fascia:
        fascia_y = 7.12
        bar = Rectangle(
            width=14.0, height=0.26,
            fill_color="#041A33", fill_opacity=0.94, stroke_width=0,
        ).move_to(np.array([0.0, fascia_y, 0.0]))
        top_trim = Line(np.array([-7.0, fascia_y + 0.13, 0.0]), np.array([7.0, fascia_y + 0.13, 0.0]), color="#1E4B7A", stroke_width=1.4)
        bot_trim = Line(np.array([-7.0, fascia_y - 0.13, 0.0]), np.array([7.0, fascia_y - 0.13, 0.0]), color="#EAB308", stroke_width=1.2, stroke_opacity=0.55)
        ribbon_txt = Text(
            "SMASH ARENA OPEN   •   BADMINTON PRO SERIES   •   COURT MASTER   •   RALLY SPORTS",
            font=p.mono_font, font_size=11.0, color="#94A3B8", weight=BOLD,
        ).move_to(np.array([0.0, fascia_y, 0.0]))
        grp.add(bar, top_trim, bot_trim, ribbon_txt)

    if layout.show_arena_scoreboard:
        sb_y = 7.86
        sb_bg = RoundedRectangle(
            corner_radius=0.05, width=4.6, height=0.24,
            fill_color="#04172D", fill_opacity=0.90,
            stroke_color="#1E4B7A", stroke_width=1.2,
        ).move_to(np.array([0.0, sb_y, 0.0]))
        sb_txt = Text(
            "BADMINTON PRO OPEN  |  DOUBLES FINAL",
            font=p.mono_font, font_size=10.5, color="#94A3B8", weight=BOLD,
        ).move_to(np.array([0.0, sb_y, 0.0]))
        grp.add(sb_bg, sb_txt)

    return grp

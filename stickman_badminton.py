"""
Stickman Badminton — Hybrid Minimalist 2D Animation (9:16, 1080x1920, 30 FPS)
Faithfully recreates the 15s climax rally (00:20.0 - 00:35.0) from input/test.mp4
with creative hybrid visual effects (motion trails, speed lines, impact bursts,
slow-motion freeze-frame dive save, camera zoom & shake).
"""

import math
import numpy as np
from manim import *

# Force exact 9:16 coordinate frame (9 units wide x 16 units tall)
config.frame_width = 9.0
config.frame_height = 16.0

# ─────────────────────────────────────────────────────────────────────────────
# COHESIVE MINIMALIST PALETTE
# ─────────────────────────────────────────────────────────────────────────────
BG_COLOR = "#F8F9FA"
COURT_FILL = "#EDF2F7"
COURT_LINE = "#CBD5E1"
NET_COLOR = "#64748B"
INK_BLACK = "#111111"
ACCENT_RED = "#E63946"   # Player B identity accent + climax highlight
ACCENT_GOLD = "#F59E0B"  # Smash peak highlight
SUBTLE_GRAY = "#94A3B8"
MONO_FONT = "DejaVu Sans Mono"

# ─────────────────────────────────────────────────────────────────────────────
# POSE LIBRARY (angles in degrees, relative to vertical/standard anatomy)
# Each pose dict:
#   hip_dy: vertical hip offset (negative = crouch/lunge/dive, positive = jump)
#   lean: torso tilt angle in degrees (positive = lean right, negative = lean left)
#   l_thigh, l_shin: left leg angles (deg from straight down, + = forward/right)
#   r_thigh, r_shin: right leg angles
#   l_uarm, l_farm: left arm angles (deg from straight down)
#   r_uarm, r_farm: right (racket) arm angles
#   racket_ang: extra wrist angle for racket relative to forearm
# ─────────────────────────────────────────────────────────────────────────────
POSES = {
    "standing": dict(
        hip_dy=0.0, lean=0,
        l_thigh=-12, l_shin=-10, r_thigh=12, r_shin=10,
        l_uarm=-20, l_farm=-10, r_uarm=25, r_farm=40, racket_ang=20,
    ),
    "ready": dict(
        hip_dy=-0.16, lean=8,
        l_thigh=-28, l_shin=-12, r_thigh=28, r_shin=12,
        l_uarm=-40, l_farm=-15, r_uarm=38, r_farm=75, racket_ang=35,
    ),
    "walk": dict(
        hip_dy=-0.05, lean=6,
        l_thigh=-22, l_shin=-28, r_thigh=24, r_shin=15,
        l_uarm=-25, l_farm=-10, r_uarm=30, r_farm=55, racket_ang=25,
    ),
    "run": dict(
        hip_dy=-0.14, lean=16,
        l_thigh=-38, l_shin=-55, r_thigh=42, r_shin=18,
        l_uarm=-50, l_farm=-20, r_uarm=45, r_farm=85, racket_ang=30,
    ),
    "side_step": dict(
        hip_dy=-0.18, lean=-8,
        l_thigh=-42, l_shin=-20, r_thigh=32, r_shin=14,
        l_uarm=-55, l_farm=-35, r_uarm=50, r_farm=80, racket_ang=25,
    ),
    "lunge_front": dict(
        hip_dy=-0.38, lean=24,
        l_thigh=-48, l_shin=-62, r_thigh=56, r_shin=12,
        l_uarm=-65, l_farm=-50, r_uarm=72, r_farm=88, racket_ang=15,
    ),
    "lunge_left": dict(
        hip_dy=-0.36, lean=-22,
        l_thigh=-56, l_shin=-15, r_thigh=46, r_shin=60,
        l_uarm=-50, l_farm=-35, r_uarm=-68, r_farm=-82, racket_ang=-18,
    ),
    "jump": dict(
        hip_dy=0.58, lean=-10,
        l_thigh=-20, l_shin=-52, r_thigh=22, r_shin=-35,
        l_uarm=-75, l_farm=-45, r_uarm=145, r_farm=165, racket_ang=18,
    ),
    "overhead_swing": dict(
        hip_dy=0.18, lean=-12,
        l_thigh=-24, l_shin=-18, r_thigh=26, r_shin=12,
        l_uarm=-65, l_farm=-30, r_uarm=150, r_farm=168, racket_ang=12,
    ),
    "smash_windup": dict(
        hip_dy=0.55, lean=-18,
        l_thigh=-22, l_shin=-55, r_thigh=28, r_shin=-40,
        l_uarm=-95, l_farm=-65, r_uarm=140, r_farm=95, racket_ang=-25,
    ),
    "smash": dict(
        hip_dy=0.45, lean=20,
        l_thigh=-30, l_shin=-45, r_thigh=35, r_shin=-10,
        l_uarm=-45, l_farm=-25, r_uarm=115, r_farm=125, racket_ang=22,
    ),
    "defense": dict(
        hip_dy=-0.34, lean=14,
        l_thigh=-42, l_shin=-24, r_thigh=42, r_shin=24,
        l_uarm=-48, l_farm=-22, r_uarm=48, r_farm=95, racket_ang=35,
    ),
    "dive_save": dict(
        hip_dy=-0.68, lean=68,
        l_thigh=-75, l_shin=-82, r_thigh=-45, r_shin=-68,
        l_uarm=-30, l_farm=-10, r_uarm=82, r_farm=90, racket_ang=12,
    ),
    "landing": dict(
        hip_dy=-0.26, lean=10,
        l_thigh=-34, l_shin=-22, r_thigh=34, r_shin=22,
        l_uarm=-35, l_farm=-18, r_uarm=42, r_farm=68, racket_ang=20,
    ),
    "celebrate": dict(
        hip_dy=0.12, lean=-4,
        l_thigh=-18, l_shin=-12, r_thigh=18, r_shin=12,
        l_uarm=-140, l_farm=-155, r_uarm=155, r_farm=165, racket_ang=10,
    ),
}


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def interpolate_pose(pose_a, pose_b, alpha):
    a = smoothstep(alpha)
    return {k: lerp(pose_a[k], pose_b[k], a) for k in pose_a}


def deg_vec(deg_from_down, length, facing=1):
    """Convert angle in degrees (0 = straight down, +90 = right, +180 = up) to 3D vector."""
    rad = math.radians(deg_from_down)
    return np.array([facing * math.sin(rad) * length, -math.cos(rad) * length, 0.0])


def build_stickman(
    base_pos,
    pose,
    scale=1.0,
    facing=1,
    accent_color=None,
    stroke_w=5.5,
):
    """
    Build a consistent minimalist stickman VGroup at `base_pos` (ground foot center).
    Racket is ALWAYS attached to the right hand (`hand_r`).
    """
    s = scale
    sw = stroke_w * (0.85 + 0.15 * s)
    head_r = 0.21 * s
    torso_len = 0.72 * s
    uarm_len = 0.35 * s
    farm_len = 0.33 * s
    thigh_len = 0.44 * s
    shin_len = 0.44 * s
    shaft_len = 0.36 * s

    base = np.array([base_pos[0], base_pos[1], 0.0])
    hip = base + np.array([0.0, (0.86 + pose["hip_dy"]) * s, 0.0])

    # Torso & head
    lean_rad = math.radians(pose["lean"])
    torso_vec = np.array([facing * math.sin(lean_rad) * torso_len, math.cos(lean_rad) * torso_len, 0.0])
    shoulder = hip + torso_vec
    neck_dir = torso_vec / (np.linalg.norm(torso_vec) + 1e-6)
    head_center = shoulder + neck_dir * (head_r + 0.06 * s)

    # Legs
    l_knee = hip + deg_vec(pose["l_thigh"], thigh_len, facing)
    l_foot = l_knee + deg_vec(pose["l_shin"], shin_len, facing)
    r_knee = hip + deg_vec(pose["r_thigh"], thigh_len, facing)
    r_foot = r_knee + deg_vec(pose["r_shin"], shin_len, facing)

    # Arms
    l_elbow = shoulder + deg_vec(pose["l_uarm"], uarm_len, facing)
    l_hand = l_elbow + deg_vec(pose["l_farm"], farm_len, facing)
    r_elbow = shoulder + deg_vec(pose["r_uarm"], uarm_len, facing)
    r_hand = r_elbow + deg_vec(pose["r_farm"], farm_len, facing)

    # Subtle ground shadow
    shadow = Ellipse(
        width=0.95 * s,
        height=0.16 * s,
        fill_color=INK_BLACK,
        fill_opacity=0.10,
        stroke_width=0,
    ).move_to(base + np.array([0.0, 0.02 * s, 0.0]))

    # Body limbs
    head = Circle(
        radius=head_r,
        color=INK_BLACK,
        stroke_width=sw,
        fill_color=BG_COLOR,
        fill_opacity=1.0,
    ).move_to(head_center)

    torso = Line(hip, shoulder, color=INK_BLACK, stroke_width=sw)
    l_leg1 = Line(hip, l_knee, color=INK_BLACK, stroke_width=sw)
    l_leg2 = Line(l_knee, l_foot, color=INK_BLACK, stroke_width=sw)
    r_leg1 = Line(hip, r_knee, color=INK_BLACK, stroke_width=sw)
    r_leg2 = Line(r_knee, r_foot, color=INK_BLACK, stroke_width=sw)
    l_arm1 = Line(shoulder, l_elbow, color=INK_BLACK, stroke_width=sw * 0.92)
    l_arm2 = Line(l_elbow, l_hand, color=INK_BLACK, stroke_width=sw * 0.92)
    r_arm1 = Line(shoulder, r_elbow, color=INK_BLACK, stroke_width=sw * 0.92)
    r_arm2 = Line(r_elbow, r_hand, color=INK_BLACK, stroke_width=sw * 0.92)

    # Minimalist Badminton Racket attached directly to right hand
    racket_deg = pose["r_farm"] + pose["racket_ang"]
    shaft_vec = deg_vec(racket_deg, shaft_len, facing)
    racket_tip_base = r_hand + shaft_vec
    shaft_dir = shaft_vec / (np.linalg.norm(shaft_vec) + 1e-6)
    racket_center = racket_tip_base + shaft_dir * (0.19 * s)

    racket_shaft = Line(r_hand, racket_tip_base, color=INK_BLACK, stroke_width=sw * 0.65)
    racket_rim_color = accent_color if accent_color else INK_BLACK
    racket_head = Ellipse(
        width=0.26 * s,
        height=0.38 * s,
        color=racket_rim_color,
        stroke_width=sw * 0.65,
        fill_color=BG_COLOR,
        fill_opacity=0.25,
    )
    angle_rad = math.atan2(shaft_dir[1], shaft_dir[0]) - math.pi / 2.0
    racket_head.rotate(angle_rad)
    racket_head.move_to(racket_center)

    group = VGroup(
        shadow,
        l_leg1, l_leg2, r_leg1, r_leg2,
        l_arm1, l_arm2,
        torso,
        head,
        r_arm1, r_arm2,
        racket_shaft, racket_head,
    )

    # Player B identity detail: minimalist colored headband across head
    if accent_color:
        band_offset = neck_dir * (0.06 * s)
        perp = np.array([-neck_dir[1], neck_dir[0], 0.0])
        p1 = head_center + band_offset - perp * (head_r * 0.92)
        p2 = head_center + band_offset + perp * (head_r * 0.92)
        headband = Line(p1, p2, color=accent_color, stroke_width=sw * 0.95)
        group.add(headband)

    # Store racket center for shuttlecock alignment
    group.racket_center = racket_center
    return group


def build_court():
    """Minimalist 2D perspective badminton court + net for 9:16 vertical frame."""
    # Trapezoid court surface (wider at bottom/near, narrower at top/far)
    bl = np.array([-3.7, -5.6, 0.0])
    br = np.array([3.7, -5.6, 0.0])
    tr = np.array([2.7, 5.2, 0.0])
    tl = np.array([-2.7, 5.2, 0.0])

    surface = Polygon(bl, br, tr, tl, fill_color=COURT_FILL, fill_opacity=1.0, stroke_color=COURT_LINE, stroke_width=3.0)

    # Inner singles sidelines
    s_bl = np.array([-3.1, -5.6, 0.0])
    s_br = np.array([3.1, -5.6, 0.0])
    s_tr = np.array([2.25, 5.2, 0.0])
    s_tl = np.array([-2.25, 5.2, 0.0])
    left_singles = Line(s_bl, s_tl, color=COURT_LINE, stroke_width=2.2)
    right_singles = Line(s_br, s_tr, color=COURT_LINE, stroke_width=2.2)

    # Service lines & center line
    near_svc = Line(np.array([-3.45, -1.6, 0.0]), np.array([3.45, -1.6, 0.0]), color=COURT_LINE, stroke_width=2.2)
    far_svc = Line(np.array([-2.95, 2.2, 0.0]), np.array([2.95, 2.2, 0.0]), color=COURT_LINE, stroke_width=2.2)
    center_near = Line(np.array([0.0, -5.6, 0.0]), np.array([0.0, -1.6, 0.0]), color=COURT_LINE, stroke_width=2.0)
    center_far = Line(np.array([0.0, 2.2, 0.0]), np.array([0.0, 5.2, 0.0]), color=COURT_LINE, stroke_width=2.0)

    # Minimalist Net at y = 0.35
    net_y = 0.35
    net_h = 0.55
    net_l = -3.35
    net_r = 3.35
    net_top = Line(np.array([net_l, net_y + net_h, 0.0]), np.array([net_r, net_y + net_h, 0.0]), color=INK_BLACK, stroke_width=4.0)
    net_bot = Line(np.array([net_l, net_y, 0.0]), np.array([net_r, net_y, 0.0]), color=NET_COLOR, stroke_width=2.0)
    post_l = Line(np.array([net_l, net_y - 0.15, 0.0]), np.array([net_l, net_y + net_h + 0.08, 0.0]), color=INK_BLACK, stroke_width=4.5)
    post_r = Line(np.array([net_r, net_y - 0.15, 0.0]), np.array([net_r, net_y + net_h + 0.08, 0.0]), color=INK_BLACK, stroke_width=4.5)

    mesh = VGroup()
    for x in np.linspace(net_l + 0.35, net_r - 0.35, 16):
        mesh.add(Line(np.array([x, net_y, 0.0]), np.array([x, net_y + net_h, 0.0]), color=NET_COLOR, stroke_width=1.0, stroke_opacity=0.45))
    mesh.add(Line(np.array([net_l, net_y + net_h * 0.5, 0.0]), np.array([net_r, net_y + net_h * 0.5, 0.0]), color=NET_COLOR, stroke_width=1.0, stroke_opacity=0.45))

    return VGroup(
        surface, left_singles, right_singles,
        near_svc, far_svc, center_near, center_far,
        mesh, net_bot, net_top, post_l, post_r,
    )


def build_shuttlecock(pos, vel_vec=None, scale=1.0):
    """High-visibility minimalist shuttlecock oriented along its velocity vector."""
    cork = Dot(ORIGIN, radius=0.085 * scale, color=INK_BLACK)
    skirt = Polygon(
        np.array([0.0, 0.0, 0.0]),
        np.array([-0.14 * scale, 0.24 * scale, 0.0]),
        np.array([0.14 * scale, 0.24 * scale, 0.0]),
        color=INK_BLACK,
        stroke_width=2.5,
        fill_color=WHITE,
        fill_opacity=0.95,
    )
    shuttle = VGroup(skirt, cork)
    if vel_vec is not None and np.linalg.norm(vel_vec[:2]) > 1e-4:
        # Cork points in direction of velocity
        ang = math.atan2(vel_vec[1], vel_vec[0]) + math.pi / 2.0
        shuttle.rotate(ang, about_point=ORIGIN)
    shuttle.move_to(pos)
    return shuttle


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    return u * u * p0 + 2 * u * t * p1 + t * t * p2


def quad_bezier_vel(p0, p1, p2, t):
    return 2 * (1.0 - t) * (p1 - p0) + 2 * t * (p2 - p1)


def build_motion_trail(p0, p1, p2, t_now, trail_len=0.28, color=INK_BLACK, max_w=4.5):
    """Fading curved motion trail behind the shuttlecock."""
    t_start = max(0.0, t_now - trail_len)
    if t_now - t_start < 0.01:
        return VGroup()
    n_seg = 10
    ts = np.linspace(t_start, t_now, n_seg + 1)
    segs = VGroup()
    for i in range(n_seg):
        frac = (i + 1) / n_seg
        a = quad_bezier(p0, p1, p2, ts[i])
        b = quad_bezier(p0, p1, p2, ts[i + 1])
        segs.add(Line(a, b, color=color, stroke_width=max_w * frac, stroke_opacity=0.65 * frac))
    return segs


def build_impact_burst(center, color=ACCENT_RED, radius=0.85, n_rays=10):
    """Crisp 2D comic/anime impact burst at smash contact point."""
    burst = VGroup()
    ring = Circle(radius=radius * 0.45, color=color, stroke_width=4.0).move_to(center)
    burst.add(ring)
    for i in range(n_rays):
        ang = i * TAU / n_rays + 0.15
        d = np.array([math.cos(ang), math.sin(ang), 0.0])
        r1 = radius * (0.35 if i % 2 == 0 else 0.5)
        r2 = radius * (1.15 if i % 2 == 0 else 0.85)
        burst.add(Line(center + d * r1, center + d * r2, color=color, stroke_width=4.0))
    return burst


def build_speed_lines(direction_vec, origin_center, color=INK_BLACK, n_lines=9):
    """Dynamic parallel speed lines emphasizing smash velocity."""
    d = direction_vec / (np.linalg.norm(direction_vec) + 1e-6)
    perp = np.array([-d[1], d[0], 0.0])
    lines = VGroup()
    for i in range(n_lines):
        off = (i - (n_lines - 1) / 2.0) * 0.42
        length = 1.6 + 0.6 * ((i * 7) % 3)
        shift = ((i * 3) % 5 - 2) * 0.35
        c = origin_center + perp * off + d * shift
        lines.add(
            Line(
                c - d * (length * 0.5),
                c + d * (length * 0.5),
                color=color,
                stroke_width=2.6,
                stroke_opacity=0.45,
            )
        )
    return lines


def make_header(tag_text, accent=INK_BLACK):
    """Minimalist top-of-frame header badge."""
    t = Text(tag_text, font=MONO_FONT, font_size=26, color=accent, weight=BOLD)
    t.to_edge(UP, buff=0.65)
    return t


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 1: INTRO (0:00 – 0:04, 4.0s)
# ─────────────────────────────────────────────────────────────────────────────
class Scene1_Intro(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        title = Text("STICKMAN BADMINTON", font=MONO_FONT, font_size=46, color=INK_BLACK, weight=BOLD)
        title.move_to(UP * 6.4)
        underline = Line(LEFT * 3.1, RIGHT * 3.1, color=ACCENT_RED, stroke_width=4.0).next_to(title, DOWN, buff=0.18)

        court = build_court()

        # Players enter into ready stance
        pA = build_stickman(np.array([-0.5, -3.5, 0.0]), POSES["ready"], scale=1.05, facing=1)
        pB = build_stickman(np.array([0.4, 2.4, 0.0]), POSES["ready"], scale=0.82, facing=-1, accent_color=ACCENT_RED)

        tag_a = Text("PLAYER A", font=MONO_FONT, font_size=20, color=INK_BLACK, weight=BOLD).move_to(np.array([-0.5, -5.9, 0.0]))
        tag_b = Text("PLAYER B", font=MONO_FONT, font_size=20, color=ACCENT_RED, weight=BOLD).move_to(np.array([0.4, 5.55, 0.0]))

        self.play(
            Write(title),
            Create(underline),
            run_time=1.0,
        )
        self.play(
            FadeIn(court, shift=UP * 0.2),
            run_time=0.8,
        )
        self.play(
            FadeIn(pA, shift=UP * 0.3),
            FadeIn(pB, shift=DOWN * 0.3),
            FadeIn(tag_a),
            FadeIn(tag_b),
            run_time=0.9,
        )
        self.wait(0.8)
        self.play(FadeOut(title, underline, tag_a, tag_b), run_time=0.5)


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 2: OPENING RALLY (0:04 – 0:11, 7.0s)
# Recreates 00:20.0 - 00:25.5: High clear -> Lunge return -> Tight net exchange
# ─────────────────────────────────────────────────────────────────────────────
class Scene2_OpeningRally(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        header = make_header("RALLY  •  01", SUBTLE_GRAY)
        self.add(court, header)

        # Beat 1 (0.0 -> 2.2s): Player B overhead clear from back-right to A's right
        t = ValueTracker(0.0)
        pA_start, pA_end = np.array([-0.8, -3.4, 0.0]), np.array([1.2, -2.5, 0.0])
        pB_start, pB_end = np.array([0.5, 2.8, 0.0]), np.array([0.1, 2.2, 0.0])
        s0, s1, s2 = np.array([0.5, 4.1, 0.0]), np.array([0.8, 5.4, 0.0]), np.array([1.8, -1.6, 0.0])

        pA_mob = always_redraw(lambda: build_stickman(
            lerp(pA_start, pA_end, smoothstep(t.get_value())),
            interpolate_pose(POSES["ready"], POSES["lunge_front"], t.get_value()),
            scale=1.05, facing=1,
        ))
        pB_mob = always_redraw(lambda: build_stickman(
            lerp(pB_start, pB_end, smoothstep(t.get_value())),
            interpolate_pose(POSES["overhead_swing"], POSES["ready"], t.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        shuttle_mob = always_redraw(lambda: build_shuttlecock(
            quad_bezier(s0, s1, s2, t.get_value()),
            quad_bezier_vel(s0, s1, s2, t.get_value()),
        ))
        trail_mob = always_redraw(lambda: build_motion_trail(s0, s1, s2, t.get_value(), trail_len=0.25, color=SUBTLE_GRAY))

        self.add(pB_mob, pA_mob, trail_mob, shuttle_mob)
        self.play(t.animate.set_value(1.0), run_time=2.1, rate_func=linear)
        self.remove(pB_mob, pA_mob, trail_mob, shuttle_mob)

        # Beat 2 (2.2 -> 4.5s): Player A lunge returns to net; Player B rushes forward to net
        t2 = ValueTracker(0.0)
        pA2_s, pA2_e = pA_end, np.array([0.4, -2.9, 0.0])
        pB2_s, pB2_e = pB_end, np.array([-0.6, 1.4, 0.0])
        b0, b1, b2 = s2, np.array([0.4, 2.0, 0.0]), np.array([-0.8, 1.8, 0.0])

        pA_mob2 = always_redraw(lambda: build_stickman(
            lerp(pA2_s, pA2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["lunge_front"], POSES["ready"], t2.get_value()),
            scale=1.05, facing=1,
        ))
        pB_mob2 = always_redraw(lambda: build_stickman(
            lerp(pB2_s, pB2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["run"], POSES["lunge_front"], t2.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        shuttle_mob2 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(b0, b1, b2, t2.get_value()),
            quad_bezier_vel(b0, b1, b2, t2.get_value()),
        ))
        trail_mob2 = always_redraw(lambda: build_motion_trail(b0, b1, b2, t2.get_value(), trail_len=0.25, color=SUBTLE_GRAY))

        self.add(pB_mob2, pA_mob2, trail_mob2, shuttle_mob2)
        self.play(t2.animate.set_value(1.0), run_time=2.1, rate_func=linear)
        self.remove(pB_mob2, pA_mob2, trail_mob2, shuttle_mob2)

        # Beat 3 (4.5 -> 7.0s): Player B low net lift -> Player A lunges forward-left for tight net reply
        t3 = ValueTracker(0.0)
        pA3_s, pA3_e = pA2_e, np.array([-1.2, -1.7, 0.0])
        pB3_s, pB3_e = pB2_e, np.array([1.2, 2.5, 0.0])
        c0, c1, c2 = b2, np.array([-1.0, 2.3, 0.0]), np.array([-1.5, -0.8, 0.0])

        pA_mob3 = always_redraw(lambda: build_stickman(
            lerp(pA3_s, pA3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["ready"], POSES["lunge_left"], t3.get_value()),
            scale=1.05, facing=1,
        ))
        pB_mob3 = always_redraw(lambda: build_stickman(
            lerp(pB3_s, pB3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["lunge_front"], POSES["side_step"], t3.get_value()),
            scale=0.82, facing=1, accent_color=ACCENT_RED,
        ))
        shuttle_mob3 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(c0, c1, c2, t3.get_value()),
            quad_bezier_vel(c0, c1, c2, t3.get_value()),
        ))
        trail_mob3 = always_redraw(lambda: build_motion_trail(c0, c1, c2, t3.get_value(), trail_len=0.25, color=INK_BLACK))

        self.add(pB_mob3, pA_mob3, trail_mob3, shuttle_mob3)
        self.play(t3.animate.set_value(1.0), run_time=2.3, rate_func=linear)
        self.wait(0.5)


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 3: FIRST SMASH & DEFENSE (0:11 – 0:19, 8.0s)
# Recreates 00:26.0 - 00:30.0: B's wide high save -> A's SMASH 1 -> B's defense
# ─────────────────────────────────────────────────────────────────────────────
class Scene3_FirstSmash(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        header = make_header("SMASH  •  ATTACK", ACCENT_RED)
        self.add(court, header)

        # Beat 1 (2.2s): Player B stretches wide right and lifts high; Player A steps back & winds up
        t1 = ValueTracker(0.0)
        pA1_s, pA1_e = np.array([-1.0, -2.0, 0.0]), np.array([0.2, -3.6, 0.0])
        pB1_s, pB1_e = np.array([1.5, 2.5, 0.0]), np.array([0.0, 2.6, 0.0])
        h0, h1, h2 = np.array([1.9, 3.0, 0.0]), np.array([0.9, 6.1, 0.0]), np.array([0.5, -1.6, 0.0])

        pA_m1 = always_redraw(lambda: build_stickman(
            lerp(pA1_s, pA1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["run"], POSES["smash_windup"], t1.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m1 = always_redraw(lambda: build_stickman(
            lerp(pB1_s, pB1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["lunge_front"], POSES["defense"], t1.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m1 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(h0, h1, h2, t1.get_value()),
            quad_bezier_vel(h0, h1, h2, t1.get_value()),
        ))
        tr_m1 = always_redraw(lambda: build_motion_trail(h0, h1, h2, t1.get_value(), trail_len=0.30, color=SUBTLE_GRAY))

        self.add(pB_m1, pA_m1, tr_m1, sh_m1)
        self.play(t1.animate.set_value(1.0), run_time=2.2, rate_func=linear)
        self.remove(pB_m1, pA_m1, tr_m1, sh_m1)

        # Beat 2 (1.3s): SMASH 1 IMPACT + SPEED LINES + CAMERA SHAKE!
        t2 = ValueTracker(0.0)
        sm0, sm1, sm2 = h2, np.array([0.2, 0.8, 0.0]), np.array([-0.1, 2.9, 0.0])
        impact = build_impact_burst(sm0, color=ACCENT_GOLD, radius=0.95)
        speed_lines = build_speed_lines(sm2 - sm0, (sm0 + sm2) * 0.5, color=ACCENT_RED, n_lines=8)

        pA_m2 = always_redraw(lambda: build_stickman(
            pA1_e,
            interpolate_pose(POSES["smash"], POSES["landing"], t2.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m2 = always_redraw(lambda: build_stickman(
            pB1_e,
            POSES["defense"],
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m2 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(sm0, sm1, sm2, t2.get_value()),
            quad_bezier_vel(sm0, sm1, sm2, t2.get_value()),
            scale=1.15,
        ))
        tr_m2 = always_redraw(lambda: build_motion_trail(sm0, sm1, sm2, t2.get_value(), trail_len=0.45, color=ACCENT_RED, max_w=6.0))

        self.add(pB_m2, pA_m2, speed_lines, tr_m2, sh_m2, impact)
        # Subtle camera shake on smash contact
        self.play(
            self.camera.frame.animate.shift(RIGHT * 0.14 + UP * 0.10),
            t2.animate.set_value(0.25),
            run_time=0.14,
            rate_func=linear,
        )
        self.play(
            self.camera.frame.animate.shift(LEFT * 0.24 + DOWN * 0.16),
            FadeOut(impact),
            t2.animate.set_value(0.55),
            run_time=0.18,
            rate_func=linear,
        )
        self.play(
            self.camera.frame.animate.move_to(ORIGIN),
            FadeOut(speed_lines),
            t2.animate.set_value(1.0),
            run_time=0.48,
            rate_func=linear,
        )
        self.remove(pB_m2, pA_m2, tr_m2, sh_m2)

        # Beat 3 (3.2s): Player B blocks low & lifts cross-court; Player A lunges left to defend
        t3 = ValueTracker(0.0)
        pA3_s, pA3_e = pA1_e, np.array([-1.5, -2.8, 0.0])
        pB3_s, pB3_e = pB1_e, np.array([-0.5, 2.4, 0.0])
        d0, d1, d2 = sm2, np.array([-0.9, 4.3, 0.0]), np.array([-1.9, -1.9, 0.0])

        pA_m3 = always_redraw(lambda: build_stickman(
            lerp(pA3_s, pA3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["landing"], POSES["lunge_left"], t3.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m3 = always_redraw(lambda: build_stickman(
            lerp(pB3_s, pB3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["defense"], POSES["ready"], t3.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m3 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(d0, d1, d2, t3.get_value()),
            quad_bezier_vel(d0, d1, d2, t3.get_value()),
        ))
        tr_m3 = always_redraw(lambda: build_motion_trail(d0, d1, d2, t3.get_value(), trail_len=0.28, color=SUBTLE_GRAY))

        self.add(pB_m3, pA_m3, tr_m3, sh_m3)
        self.play(t3.animate.set_value(1.0), run_time=2.5, rate_func=linear)
        self.wait(0.8)


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 4: CLIMAX — DIVING SAVE (SLOW-MO + FREEZE) & FINISHING SMASH (11.0s)
# Recreates 00:31.0 - 00:35.0
# ─────────────────────────────────────────────────────────────────────────────
class Scene4_ClimaxDiveAndFinish(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        header = make_header("CLIMAX  •  DIVE SAVE", ACCENT_RED)
        self.add(court, header)

        # Beat 1 (1.8s): Player A plays a razor-sharp net drop; Player B sprints & dives!
        t1 = ValueTracker(0.0)
        pA1_s, pA1_e = np.array([-1.2, -2.5, 0.0]), np.array([-0.2, -3.2, 0.0])
        pB1_s, pB1_e = np.array([-0.5, 2.7, 0.0]), np.array([0.8, 1.4, 0.0])
        dr0, dr1, dr2 = np.array([-1.1, -1.1, 0.0]), np.array([0.1, 1.6, 0.0]), np.array([1.4, 1.5, 0.0])

        pA_m1 = always_redraw(lambda: build_stickman(
            lerp(pA1_s, pA1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["lunge_left"], POSES["ready"], t1.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m1 = always_redraw(lambda: build_stickman(
            lerp(pB1_s, pB1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["run"], POSES["dive_save"], t1.get_value()),
            scale=0.82, facing=1, accent_color=ACCENT_RED,
        ))
        sh_m1 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(dr0, dr1, dr2, t1.get_value()),
            quad_bezier_vel(dr0, dr1, dr2, t1.get_value()),
        ))
        tr_m1 = always_redraw(lambda: build_motion_trail(dr0, dr1, dr2, t1.get_value(), trail_len=0.30, color=INK_BLACK))

        self.add(pB_m1, pA_m1, tr_m1, sh_m1)
        # Zoom in slightly as Player B dives for the impossible save (slow motion!)
        self.play(
            t1.animate.set_value(1.0),
            self.camera.frame.animate.scale(0.76).move_to(np.array([0.6, 1.6, 0.0])),
            run_time=2.2,
            rate_func=rate_functions.ease_out_cubic,
        )

        # FREEZE FRAME HIGHLIGHT on the diving save!
        highlight_ring = Circle(radius=1.05, color=ACCENT_RED, stroke_width=4.0).move_to(np.array([1.15, 1.65, 0.0]))
        dive_label = Text("IMPOSSIBLE SAVE!", font=MONO_FONT, font_size=26, color=ACCENT_RED, weight=BOLD)
        dive_label.move_to(np.array([0.6, 3.2, 0.0]))
        self.play(Create(highlight_ring), FadeIn(dive_label, shift=UP * 0.15), run_time=0.45)
        self.wait(0.85)  # Freeze-frame breathing room!
        self.play(
            FadeOut(highlight_ring, dive_label),
            self.camera.frame.animate.scale(1.0 / 0.76).move_to(ORIGIN),
            run_time=0.55,
        )
        self.remove(pB_m1, pA_m1, tr_m1, sh_m1)

        # Beat 2 (1.8s): Shuttle pops high off B's desperate save -> A jumps for FINISHING SMASH!
        t2 = ValueTracker(0.0)
        pA2_s, pA2_e = pA1_e, np.array([0.1, -2.8, 0.0])
        pB2_s, pB2_e = pB1_e, np.array([0.4, 2.2, 0.0])
        pop0, pop1, pop2 = dr2, np.array([0.6, 3.6, 0.0]), np.array([0.3, -0.9, 0.0])

        pA_m2 = always_redraw(lambda: build_stickman(
            lerp(pA2_s, pA2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["ready"], POSES["smash_windup"], t2.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m2 = always_redraw(lambda: build_stickman(
            lerp(pB2_s, pB2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["dive_save"], POSES["defense"], t2.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m2 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(pop0, pop1, pop2, t2.get_value()),
            quad_bezier_vel(pop0, pop1, pop2, t2.get_value()),
        ))
        tr_m2 = always_redraw(lambda: build_motion_trail(pop0, pop1, pop2, t2.get_value(), trail_len=0.30, color=SUBTLE_GRAY))

        self.add(pB_m2, pA_m2, tr_m2, sh_m2)
        self.play(t2.animate.set_value(1.0), run_time=1.8, rate_func=linear)
        self.remove(pB_m2, pA_m2, tr_m2, sh_m2)

        # Beat 3 (1.4s): FINISHING SMASH — full impact burst + speed lines + camera shake!
        t3 = ValueTracker(0.0)
        fin0, fin1, fin2 = pop2, np.array([-0.5, 1.0, 0.0]), np.array([-1.4, 2.6, 0.0])
        burst = build_impact_burst(fin0, color=ACCENT_RED, radius=1.15, n_rays=12)
        slines = build_speed_lines(fin2 - fin0, (fin0 + fin2) * 0.5, color=ACCENT_GOLD, n_lines=11)

        pA_m3 = always_redraw(lambda: build_stickman(
            pA2_e,
            interpolate_pose(POSES["smash"], POSES["landing"], t3.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m3 = always_redraw(lambda: build_stickman(
            lerp(pB2_e, np.array([-0.9, 2.3, 0.0]), smoothstep(t3.get_value())),
            interpolate_pose(POSES["defense"], POSES["lunge_left"], t3.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m3 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(fin0, fin1, fin2, t3.get_value()),
            quad_bezier_vel(fin0, fin1, fin2, t3.get_value()),
            scale=1.2,
        ))
        tr_m3 = always_redraw(lambda: build_motion_trail(fin0, fin1, fin2, t3.get_value(), trail_len=0.50, color=ACCENT_RED, max_w=7.0))

        self.add(pB_m3, pA_m3, slines, tr_m3, sh_m3, burst)
        self.play(
            self.camera.frame.animate.shift(LEFT * 0.18 + UP * 0.12),
            t3.animate.set_value(0.28),
            run_time=0.14,
            rate_func=linear,
        )
        self.play(
            self.camera.frame.animate.shift(RIGHT * 0.30 + DOWN * 0.20),
            FadeOut(burst),
            t3.animate.set_value(0.60),
            run_time=0.18,
            rate_func=linear,
        )
        self.play(
            self.camera.frame.animate.move_to(ORIGIN),
            FadeOut(slines),
            t3.animate.set_value(1.0),
            run_time=0.55,
            rate_func=linear,
        )
        self.remove(pB_m3, pA_m3, tr_m3, sh_m3)

        # Beat 4 (2.0s): Final shuttle drops clean on B's back-left floor — POINT!
        pA_end_mob = build_stickman(np.array([-0.4, -2.2, 0.0]), POSES["lunge_front"], scale=1.05, facing=1)
        pB_end_mob = build_stickman(np.array([-0.9, 2.3, 0.0]), POSES["lunge_left"], scale=0.82, facing=-1, accent_color=ACCENT_RED)
        floor_shuttle = build_shuttlecock(np.array([-1.6, 2.6, 0.0]), np.array([0.0, -1.0, 0.0]))
        bounce_ring = Circle(radius=0.35, color=ACCENT_RED, stroke_width=3.5).move_to(np.array([-1.6, 2.6, 0.0]))
        self.add(pB_end_mob, pA_end_mob, floor_shuttle)
        self.play(Create(bounce_ring), run_time=0.35)
        self.play(bounce_ring.animate.scale(1.8).set_opacity(0.0), run_time=0.55)
        self.wait(1.0)


# ─────────────────────────────────────────────────────────────────────────────
# SCENE 5: VICTORY & OUTRO (0:30 – 0:35, 5.0s)
# ─────────────────────────────────────────────────────────────────────────────
class Scene5_VictoryOutro(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        self.add(court)

        t = ValueTracker(0.0)
        pA_mob = always_redraw(lambda: build_stickman(
            np.array([0.0, -2.8, 0.0]),
            interpolate_pose(POSES["standing"], POSES["celebrate"], t.get_value()),
            scale=1.10, facing=1,
        ))
        pB_mob = always_redraw(lambda: build_stickman(
            np.array([-0.6, 2.4, 0.0]),
            interpolate_pose(POSES["landing"], POSES["standing"], t.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))

        badge = Text("POINT  •  PLAYER A", font=MONO_FONT, font_size=38, color=INK_BLACK, weight=BOLD).move_to(UP * 6.3)
        sub = Text("STICKMAN BADMINTON", font=MONO_FONT, font_size=22, color=ACCENT_RED, weight=BOLD).next_to(badge, DOWN, buff=0.22)

        self.add(pB_mob, pA_mob)
        self.play(
            t.animate.set_value(1.0),
            Write(badge),
            FadeIn(sub, shift=UP * 0.15),
            run_time=1.4,
        )
        self.wait(2.4)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
        self.wait(0.4)


# ─────────────────────────────────────────────────────────────────────────────
# EXTRA SCENES FOR FULL 44s INPUT VIDEO COVERAGE (00:00-00:19 & 00:36-00:44)
# ─────────────────────────────────────────────────────────────────────────────
class Scene_EarlyRally_00_09(Scene):
    """Recreates 00:00 - 00:09: Overhead clears, wide ready stance, left low save."""
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        header = make_header("RALLY  •  00:00 - 00:09", SUBTLE_GRAY)
        self.add(court, header)

        # Beat 1 (2.2s): A overhead clear -> B defends from back-right
        t1 = ValueTracker(0.0)
        pA1_s, pA1_e = np.array([-0.4, -3.3, 0.0]), np.array([0.0, -3.4, 0.0])
        pB1_s, pB1_e = np.array([0.6, 2.5, 0.0]), np.array([0.8, 2.8, 0.0])
        a0, a1, a2 = np.array([-0.1, -1.6, 0.0]), np.array([0.4, 4.8, 0.0]), np.array([1.0, 3.3, 0.0])

        pA_m1 = always_redraw(lambda: build_stickman(
            lerp(pA1_s, pA1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["overhead_swing"], POSES["ready"], t1.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m1 = always_redraw(lambda: build_stickman(
            lerp(pB1_s, pB1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["ready"], POSES["overhead_swing"], t1.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m1 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(a0, a1, a2, t1.get_value()),
            quad_bezier_vel(a0, a1, a2, t1.get_value()),
        ))
        tr_m1 = always_redraw(lambda: build_motion_trail(a0, a1, a2, t1.get_value(), trail_len=0.25, color=SUBTLE_GRAY))

        self.add(pB_m1, pA_m1, tr_m1, sh_m1)
        self.play(t1.animate.set_value(1.0), run_time=2.1, rate_func=linear)
        self.remove(pB_m1, pA_m1, tr_m1, sh_m1)

        # Beat 2 (2.2s): B drives cross-court -> A leans low left to lift
        t2 = ValueTracker(0.0)
        pA2_s, pA2_e = pA1_e, np.array([-0.9, -3.1, 0.0])
        pB2_s, pB2_e = pB1_e, np.array([0.2, 2.4, 0.0])
        b0, b1, b2 = a2, np.array([-0.2, 1.5, 0.0]), np.array([-1.3, -2.3, 0.0])

        pA_m2 = always_redraw(lambda: build_stickman(
            lerp(pA2_s, pA2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["ready"], POSES["lunge_left"], t2.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m2 = always_redraw(lambda: build_stickman(
            lerp(pB2_s, pB2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["overhead_swing"], POSES["ready"], t2.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m2 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(b0, b1, b2, t2.get_value()),
            quad_bezier_vel(b0, b1, b2, t2.get_value()),
        ))
        tr_m2 = always_redraw(lambda: build_motion_trail(b0, b1, b2, t2.get_value(), trail_len=0.25, color=SUBTLE_GRAY))

        self.add(pB_m2, pA_m2, tr_m2, sh_m2)
        self.play(t2.animate.set_value(1.0), run_time=2.1, rate_func=linear)
        self.remove(pB_m2, pA_m2, tr_m2, sh_m2)

        # Beat 3 (2.1s): A lifts high back -> B sets up overhead
        t3 = ValueTracker(0.0)
        pA3_s, pA3_e = pA2_e, np.array([0.1, -3.4, 0.0])
        pB3_s, pB3_e = pB2_e, np.array([0.5, 2.7, 0.0])
        c0, c1, c2 = b2, np.array([-0.3, 5.1, 0.0]), np.array([0.6, 3.6, 0.0])

        pA_m3 = always_redraw(lambda: build_stickman(
            lerp(pA3_s, pA3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["lunge_left"], POSES["ready"], t3.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m3 = always_redraw(lambda: build_stickman(
            lerp(pB3_s, pB3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["ready"], POSES["overhead_swing"], t3.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m3 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(c0, c1, c2, t3.get_value()),
            quad_bezier_vel(c0, c1, c2, t3.get_value()),
        ))
        tr_m3 = always_redraw(lambda: build_motion_trail(c0, c1, c2, t3.get_value(), trail_len=0.25, color=SUBTLE_GRAY))

        self.add(pB_m3, pA_m3, tr_m3, sh_m3)
        self.play(t3.animate.set_value(1.0), run_time=2.1, rate_func=linear)


class Scene_MidRally_10_19(Scene):
    """Recreates 00:10 - 00:19: Wide back-left lunge save, net-to-back tempo escalation."""
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        header = make_header("RALLY  •  00:10 - 00:19", SUBTLE_GRAY)
        self.add(court, header)

        # Beat 1 (2.1s): B sharp cross-court -> A wide lunge back-left (00:11)
        t1 = ValueTracker(0.0)
        pA1_s, pA1_e = np.array([0.1, -3.4, 0.0]), np.array([-1.9, -3.6, 0.0])
        pB1_s, pB1_e = np.array([0.5, 2.7, 0.0]), np.array([0.0, 2.2, 0.0])
        a0, a1, a2 = np.array([0.6, 3.6, 0.0]), np.array([-0.8, 1.8, 0.0]), np.array([-2.2, -2.9, 0.0])

        pA_m1 = always_redraw(lambda: build_stickman(
            lerp(pA1_s, pA1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["run"], POSES["lunge_left"], t1.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m1 = always_redraw(lambda: build_stickman(
            lerp(pB1_s, pB1_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["overhead_swing"], POSES["ready"], t1.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m1 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(a0, a1, a2, t1.get_value()),
            quad_bezier_vel(a0, a1, a2, t1.get_value()),
        ))
        tr_m1 = always_redraw(lambda: build_motion_trail(a0, a1, a2, t1.get_value(), trail_len=0.28, color=INK_BLACK))

        self.add(pB_m1, pA_m1, tr_m1, sh_m1)
        self.play(t1.animate.set_value(1.0), run_time=2.1, rate_func=linear)
        self.remove(pB_m1, pA_m1, tr_m1, sh_m1)

        # Beat 2 (2.2s): A clears high back -> B stretches wide right (00:16)
        t2 = ValueTracker(0.0)
        pA2_s, pA2_e = pA1_e, np.array([-0.2, -3.1, 0.0])
        pB2_s, pB2_e = pB1_e, np.array([1.2, 2.6, 0.0])
        b0, b1, b2 = a2, np.array([-0.4, 5.2, 0.0]), np.array([1.5, 3.2, 0.0])

        pA_m2 = always_redraw(lambda: build_stickman(
            lerp(pA2_s, pA2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["lunge_left"], POSES["ready"], t2.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m2 = always_redraw(lambda: build_stickman(
            lerp(pB2_s, pB2_e, smoothstep(t2.get_value())),
            interpolate_pose(POSES["side_step"], POSES["lunge_front"], t2.get_value()),
            scale=0.82, facing=1, accent_color=ACCENT_RED,
        ))
        sh_m2 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(b0, b1, b2, t2.get_value()),
            quad_bezier_vel(b0, b1, b2, t2.get_value()),
        ))
        tr_m2 = always_redraw(lambda: build_motion_trail(b0, b1, b2, t2.get_value(), trail_len=0.25, color=SUBTLE_GRAY))

        self.add(pB_m2, pA_m2, tr_m2, sh_m2)
        self.play(t2.animate.set_value(1.0), run_time=2.2, rate_func=linear)
        self.remove(pB_m2, pA_m2, tr_m2, sh_m2)

        # Beat 3 (2.1s): B drops to right-front -> A lunges forward-right (00:18)
        t3 = ValueTracker(0.0)
        pA3_s, pA3_e = pA2_e, np.array([1.1, -2.4, 0.0])
        pB3_s, pB3_e = pB2_e, np.array([0.4, 2.5, 0.0])
        c0, c1, c2 = b2, np.array([1.2, 1.4, 0.0]), np.array([1.4, -1.6, 0.0])

        pA_m3 = always_redraw(lambda: build_stickman(
            lerp(pA3_s, pA3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["run"], POSES["lunge_front"], t3.get_value()),
            scale=1.05, facing=1,
        ))
        pB_m3 = always_redraw(lambda: build_stickman(
            lerp(pB3_s, pB3_e, smoothstep(t3.get_value())),
            interpolate_pose(POSES["lunge_front"], POSES["ready"], t3.get_value()),
            scale=0.82, facing=-1, accent_color=ACCENT_RED,
        ))
        sh_m3 = always_redraw(lambda: build_shuttlecock(
            quad_bezier(c0, c1, c2, t3.get_value()),
            quad_bezier_vel(c0, c1, c2, t3.get_value()),
        ))
        tr_m3 = always_redraw(lambda: build_motion_trail(c0, c1, c2, t3.get_value(), trail_len=0.25, color=INK_BLACK))

        self.add(pB_m3, pA_m3, tr_m3, sh_m3)
        self.play(t3.animate.set_value(1.0), run_time=2.1, rate_func=linear)


class Scene_SlowMoReplay_36_44(MovingCameraScene):
    """Recreates 00:36 - 00:44: Reverse-angle slow-motion replay from behind Player B."""
    def construct(self):
        self.camera.background_color = BG_COLOR
        court = build_court()
        header = make_header("SLOW-MO REPLAY  •  REVERSE ANGLE", ACCENT_RED)
        self.add(court, header)

        # Reverse perspective: Player B (red accent) is now NEAR/BOTTOM, Player A (black) is FAR/TOP!
        t1 = ValueTracker(0.0)
        pB_s, pB_e = np.array([-0.4, -3.1, 0.0]), np.array([0.9, -2.1, 0.0])
        pA_s, pA_e = np.array([-0.5, 2.2, 0.0]), np.array([0.8, 1.5, 0.0])
        r0, r1, r2 = np.array([-0.3, 2.0, 0.0]), np.array([0.4, 0.6, 0.0]), np.array([1.4, -1.7, 0.0])

        pB_near = always_redraw(lambda: build_stickman(
            lerp(pB_s, pB_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["run"], POSES["dive_save"], t1.get_value()),
            scale=1.08, facing=1, accent_color=ACCENT_RED,
        ))
        pA_far = always_redraw(lambda: build_stickman(
            lerp(pA_s, pA_e, smoothstep(t1.get_value())),
            interpolate_pose(POSES["ready"], POSES["lunge_front"], t1.get_value()),
            scale=0.82, facing=1,
        ))
        sh_rep = always_redraw(lambda: build_shuttlecock(
            quad_bezier(r0, r1, r2, t1.get_value()),
            quad_bezier_vel(r0, r1, r2, t1.get_value()),
            scale=1.1,
        ))
        tr_rep = always_redraw(lambda: build_motion_trail(r0, r1, r2, t1.get_value(), trail_len=0.35, color=ACCENT_RED))

        self.add(pA_far, pB_near, tr_rep, sh_rep)
        self.play(
            t1.animate.set_value(1.0),
            self.camera.frame.animate.scale(0.84).move_to(np.array([0.3, -1.2, 0.0])),
            run_time=3.4,
            rate_func=rate_functions.ease_out_sine,
        )
        self.wait(0.8)
        self.play(
            self.camera.frame.animate.scale(1.0 / 0.84).move_to(ORIGIN),
            FadeOut(header),
            run_time=0.8,
        )

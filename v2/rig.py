"""
v2/rig.py — Shared Parametric Character Rig for Stickman Badminton V2.0.

Enforces strict bone-length invariants, explicit joint hierarchy:
  head -> neck -> shoulder -> torso -> hip
  shoulder -> l_elbow / r_elbow -> l_wrist / r_wrist
  hip -> l_knee / r_knee -> l_ankle / r_ankle
Exports exact wrist & racket-head world coordinates for Contact Detection.
"""

from dataclasses import dataclass
import math
import numpy as np
from manim import Circle, Ellipse, Line, VGroup

from v2 import BG_COLOR, INK_BLACK
from v2.objects import build_badminton_racket


@dataclass(frozen=True)
class BoneProportions:
    """Immutable bone lengths (in Manim units at scale=1.0)."""
    head_r: float = 0.205
    neck_len: float = 0.065
    torso_len: float = 0.72
    shoulder_half_w: float = 0.08
    upper_arm: float = 0.35
    forearm: float = 0.33
    thigh: float = 0.44
    shin: float = 0.44
    hip_base_h: float = 0.85
    racket_handle: float = 0.14
    racket_shaft: float = 0.28
    racket_head_h: float = 0.38
    racket_head_w: float = 0.27


DEFAULT_BONES = BoneProportions()


@dataclass
class JointState:
    base: np.ndarray
    hip: np.ndarray
    shoulder: np.ndarray
    l_shoulder: np.ndarray
    r_shoulder: np.ndarray
    neck: np.ndarray
    head_center: np.ndarray
    l_knee: np.ndarray
    l_ankle: np.ndarray
    r_knee: np.ndarray
    r_ankle: np.ndarray
    l_elbow: np.ndarray
    l_wrist: np.ndarray
    r_elbow: np.ndarray
    r_wrist: np.ndarray
    racket_dir: np.ndarray
    racket_head_center: np.ndarray
    neck_dir: np.ndarray


# ─────────────────────────────────────────────────────────────────────────────
# V2.0 ATHLETIC POSE LIBRARY (continuous badminton biomechanics)
# Angles in degrees from straight down (0=down, +90=forward, +180=up).
# torso_twist in [-1, 1] gives 2.5D shoulder perspective during rotation.
# ─────────────────────────────────────────────────────────────────────────────
POSES_V2 = {
    "standing": dict(
        hip_dy=0.0, lean=0.0, twist=0.2,
        l_thigh=-11.0, l_shin=-9.0, r_thigh=11.0, r_shin=9.0,
        l_uarm=-18.0, l_farm=-8.0, r_uarm=24.0, r_farm=42.0, wrist_ang=18.0,
    ),
    "ready": dict(
        hip_dy=-0.16, lean=9.0, twist=0.35,
        l_thigh=-28.0, l_shin=-14.0, r_thigh=28.0, r_shin=12.0,
        l_uarm=-38.0, l_farm=-12.0, r_uarm=36.0, r_farm=78.0, wrist_ang=32.0,
    ),
    "run_a": dict(
        hip_dy=-0.12, lean=16.0, twist=0.45,
        l_thigh=-36.0, l_shin=-56.0, r_thigh=40.0, r_shin=18.0,
        l_uarm=-48.0, l_farm=-18.0, r_uarm=42.0, r_farm=84.0, wrist_ang=26.0,
    ),
    "run_b": dict(
        hip_dy=-0.10, lean=14.0, twist=0.30,
        l_thigh=34.0, l_shin=14.0, r_thigh=-34.0, r_shin=-52.0,
        l_uarm=28.0, l_farm=45.0, r_uarm=32.0, r_farm=72.0, wrist_ang=28.0,
    ),
    "side_step": dict(
        hip_dy=-0.20, lean=-10.0, twist=0.25,
        l_thigh=-44.0, l_shin=-22.0, r_thigh=34.0, r_shin=14.0,
        l_uarm=-54.0, l_farm=-34.0, r_uarm=48.0, r_farm=82.0, wrist_ang=24.0,
    ),
    "lunge_front": dict(
        hip_dy=-0.38, lean=25.0, twist=0.55,
        l_thigh=-48.0, l_shin=-64.0, r_thigh=58.0, r_shin=12.0,
        l_uarm=-66.0, l_farm=-50.0, r_uarm=74.0, r_farm=92.0, wrist_ang=14.0,
    ),
    "lunge_left": dict(
        hip_dy=-0.36, lean=-22.0, twist=-0.50,
        l_thigh=-56.0, l_shin=-14.0, r_thigh=46.0, r_shin=60.0,
        l_uarm=-46.0, l_farm=-32.0, r_uarm=-66.0, r_farm=-82.0, wrist_ang=-16.0,
    ),
    "overhead_prep": dict(
        hip_dy=-0.10, lean=-14.0, twist=-0.65,
        l_thigh=-26.0, l_shin=-22.0, r_thigh=24.0, r_shin=12.0,
        l_uarm=-88.0, l_farm=-62.0, r_uarm=126.0, r_farm=82.0, wrist_ang=-28.0,
    ),
    "overhead_contact": dict(
        hip_dy=0.20, lean=4.0, twist=0.20,
        l_thigh=-22.0, l_shin=-18.0, r_thigh=24.0, r_shin=8.0,
        l_uarm=-56.0, l_farm=-24.0, r_uarm=154.0, r_farm=168.0, wrist_ang=10.0,
    ),
    "overhead_follow": dict(
        hip_dy=-0.12, lean=16.0, twist=0.65,
        l_thigh=-30.0, l_shin=-20.0, r_thigh=30.0, r_shin=14.0,
        l_uarm=-32.0, l_farm=-10.0, r_uarm=62.0, r_farm=40.0, wrist_ang=26.0,
    ),

    # ── 8-PHASE SMASH BIOMECHANICS ──────────────────────────────────────────
    # 1. Preparation: load legs, point non-racket arm up, coil shoulders
    "smash_prep": dict(
        hip_dy=-0.28, lean=-16.0, twist=-0.75,
        l_thigh=-34.0, l_shin=-44.0, r_thigh=36.0, r_shin=-10.0,
        l_uarm=-120.0, l_farm=-105.0, r_uarm=112.0, r_farm=65.0, wrist_ang=-35.0,
    ),
    # 2. Jump: explosive vertical launch, legs tuck back
    "smash_jump": dict(
        hip_dy=0.52, lean=-18.0, twist=-0.85,
        l_thigh=-18.0, l_shin=-68.0, r_thigh=26.0, r_shin=-48.0,
        l_uarm=-115.0, l_farm=-92.0, r_uarm=132.0, r_farm=78.0, wrist_ang=-38.0,
    ),
    # 3. Body Rotation: hips & chest uncoil forward, elbow leads high
    "smash_rotate": dict(
        hip_dy=0.64, lean=-6.0, twist=0.10,
        l_thigh=-24.0, l_shin=-62.0, r_thigh=30.0, r_shin=-34.0,
        l_uarm=-65.0, l_farm=-32.0, r_uarm=148.0, r_farm=110.0, wrist_ang=-26.0,
    ),
    # 4. Racket Acceleration: whip forearm upward-forward before impact
    "smash_accel": dict(
        hip_dy=0.60, lean=8.0, twist=0.45,
        l_thigh=-28.0, l_shin=-52.0, r_thigh=32.0, r_shin=-16.0,
        l_uarm=-48.0, l_farm=-20.0, r_uarm=142.0, r_farm=148.0, wrist_ang=-6.0,
    ),
    # 5. Contact: peak extension + steep downward wrist snap
    "smash_contact": dict(
        hip_dy=0.54, lean=18.0, twist=0.65,
        l_thigh=-32.0, l_shin=-42.0, r_thigh=36.0, r_shin=-6.0,
        l_uarm=-38.0, l_farm=-18.0, r_uarm=130.0, r_farm=136.0, wrist_ang=22.0,
    ),
    # 6. Follow-through: arm sweeps down across torso while descending
    "smash_follow": dict(
        hip_dy=0.18, lean=24.0, twist=0.80,
        l_thigh=-34.0, l_shin=-32.0, r_thigh=40.0, r_shin=10.0,
        l_uarm=-28.0, l_farm=-12.0, r_uarm=58.0, r_farm=28.0, wrist_ang=32.0,
    ),
    # 7. Landing: knees absorb impact, low balanced center of gravity
    "smash_land": dict(
        hip_dy=-0.30, lean=14.0, twist=0.40,
        l_thigh=-38.0, l_shin=-26.0, r_thigh=42.0, r_shin=18.0,
        l_uarm=-34.0, l_farm=-14.0, r_uarm=38.0, r_farm=56.0, wrist_ang=24.0,
    ),
    # 8. Recovery: spring back to active ready stance
    "smash_recover": dict(
        hip_dy=-0.16, lean=8.0, twist=0.30,
        l_thigh=-28.0, l_shin=-14.0, r_thigh=28.0, r_shin=12.0,
        l_uarm=-38.0, l_farm=-12.0, r_uarm=36.0, r_farm=76.0, wrist_ang=30.0,
    ),

    # ── DEFENSIVE STANCE ────────────────────────────────────────────────────
    "defense_low": dict(
        hip_dy=-0.34, lean=14.0, twist=0.30,
        l_thigh=-42.0, l_shin=-24.0, r_thigh=42.0, r_shin=24.0,
        l_uarm=-48.0, l_farm=-22.0, r_uarm=46.0, r_farm=94.0, wrist_ang=32.0,
    ),
    "defense_block": dict(
        hip_dy=-0.30, lean=18.0, twist=0.50,
        l_thigh=-40.0, l_shin=-20.0, r_thigh=44.0, r_shin=20.0,
        l_uarm=-56.0, l_farm=-34.0, r_uarm=66.0, r_farm=108.0, wrist_ang=22.0,
    ),

    # ── 7-PHASE DEFENSIVE DIVE SAVE BIOMECHANICS ────────────────────────────
    # 1. Run: urgent sprint toward shuttle
    "dive_run": dict(
        hip_dy=-0.16, lean=20.0, twist=0.45,
        l_thigh=-40.0, l_shin=-60.0, r_thigh=44.0, r_shin=20.0,
        l_uarm=-52.0, l_farm=-24.0, r_uarm=48.0, r_farm=86.0, wrist_ang=22.0,
    ),
    # 2. Plant Foot: deep planted front foot, center of gravity drops low
    "dive_plant": dict(
        hip_dy=-0.42, lean=32.0, twist=0.55,
        l_thigh=-54.0, l_shin=-72.0, r_thigh=62.0, r_shin=8.0,
        l_uarm=-62.0, l_farm=-38.0, r_uarm=64.0, r_farm=86.0, wrist_ang=14.0,
    ),
    # 3. Launch: push off plant foot, body pitches forward-downward
    "dive_launch": dict(
        hip_dy=-0.48, lean=52.0, twist=0.65,
        l_thigh=-68.0, l_shin=-84.0, r_thigh=-24.0, r_shin=-56.0,
        l_uarm=-44.0, l_farm=-18.0, r_uarm=76.0, r_farm=92.0, wrist_ang=10.0,
    ),
    # 4. Reach: full horizontal extension just above court surface
    "dive_reach": dict(
        hip_dy=-0.62, lean=68.0, twist=0.70,
        l_thigh=-76.0, l_shin=-84.0, r_thigh=-46.0, r_shin=-72.0,
        l_uarm=-26.0, l_farm=-8.0, r_uarm=84.0, r_farm=94.0, wrist_ang=8.0,
    ),
    # 5. Contact: wrist flicks shuttle upward at floor level
    "dive_contact": dict(
        hip_dy=-0.68, lean=72.0, twist=0.72,
        l_thigh=-78.0, l_shin=-86.0, r_thigh=-50.0, r_shin=-76.0,
        l_uarm=-22.0, l_farm=-4.0, r_uarm=88.0, r_farm=106.0, wrist_ang=18.0,
    ),
    # 6. Landing: non-racket hand braces on court, knees tuck for slide
    "dive_land": dict(
        hip_dy=-0.70, lean=56.0, twist=0.45,
        l_thigh=-64.0, l_shin=-82.0, r_thigh=18.0, r_shin=-74.0,
        l_uarm=18.0, l_farm=6.0, r_uarm=66.0, r_farm=78.0, wrist_ang=20.0,
    ),
    # 7. Recovery: push off floor back to athletic stance
    "dive_recover": dict(
        hip_dy=-0.34, lean=22.0, twist=0.35,
        l_thigh=-38.0, l_shin=-42.0, r_thigh=44.0, r_shin=10.0,
        l_uarm=-24.0, l_farm=-10.0, r_uarm=42.0, r_farm=76.0, wrist_ang=26.0,
    ),

    # ── CELEBRATION ─────────────────────────────────────────────────────────
    "celebrate_rise": dict(
        hip_dy=0.06, lean=-4.0, twist=0.20,
        l_thigh=-16.0, l_shin=-10.0, r_thigh=16.0, r_shin=10.0,
        l_uarm=-105.0, l_farm=-125.0, r_uarm=125.0, r_farm=145.0, wrist_ang=12.0,
    ),
    "celebrate_peak": dict(
        hip_dy=0.14, lean=-6.0, twist=0.25,
        l_thigh=-18.0, l_shin=-12.0, r_thigh=18.0, r_shin=12.0,
        l_uarm=-145.0, l_farm=-158.0, r_uarm=156.0, r_farm=168.0, wrist_ang=10.0,
    ),
}


def deg_vec(deg_from_down: float, length: float, facing: int = 1) -> np.ndarray:
    rad = math.radians(deg_from_down)
    return np.array([facing * math.sin(rad) * length, -math.cos(rad) * length, 0.0])


class StickmanRig:
    """Shared character rig for both players with strict bone-length stability."""

    def __init__(
        self,
        scale: float = 1.0,
        accent_color: str | None = None,
        stroke_w: float = 5.4,
        bones: BoneProportions = DEFAULT_BONES,
    ):
        self.scale = scale
        self.accent_color = accent_color
        self.stroke_w = stroke_w
        self.bones = bones

    def compute_joints(self, base_pos: np.ndarray, pose: dict, facing: int = 1) -> JointState:
        s = self.scale
        b = self.bones
        base = np.array([float(base_pos[0]), float(base_pos[1]), 0.0])
        hip = base + np.array([0.0, (b.hip_base_h + pose["hip_dy"]) * s, 0.0])

        # Torso & head (constant torso_len)
        lean_rad = math.radians(pose["lean"])
        torso_dir = np.array([facing * math.sin(lean_rad), math.cos(lean_rad), 0.0])
        shoulder = hip + torso_dir * (b.torso_len * s)
        neck = shoulder + torso_dir * (b.neck_len * s)
        head_center = neck + torso_dir * (b.head_r * s)

        # 2.5D shoulder offset from twist (gives readable body rotation in smash)
        perp = np.array([torso_dir[1], -torso_dir[0], 0.0])
        sh_off = perp * (b.shoulder_half_w * s * pose.get("twist", 0.3) * facing)
        l_shoulder = shoulder - sh_off
        r_shoulder = shoulder + sh_off

        # Legs (constant thigh & shin lengths)
        l_knee = hip + deg_vec(pose["l_thigh"], b.thigh * s, facing)
        l_ankle = l_knee + deg_vec(pose["l_shin"], b.shin * s, facing)
        r_knee = hip + deg_vec(pose["r_thigh"], b.thigh * s, facing)
        r_ankle = r_knee + deg_vec(pose["r_shin"], b.shin * s, facing)

        # Arms (constant upper_arm & forearm lengths)
        l_elbow = l_shoulder + deg_vec(pose["l_uarm"], b.upper_arm * s, facing)
        l_wrist = l_elbow + deg_vec(pose["l_farm"], b.forearm * s, facing)
        r_elbow = r_shoulder + deg_vec(pose["r_uarm"], b.upper_arm * s, facing)
        r_wrist = r_elbow + deg_vec(pose["r_farm"], b.forearm * s, facing)

        # Racket direction locked to wrist
        racket_deg = pose["r_farm"] + pose["wrist_ang"]
        racket_dir = deg_vec(racket_deg, 1.0, facing)
        racket_dist = (b.racket_handle + b.racket_shaft + b.racket_head_h * 0.52) * s
        racket_head_center = r_wrist + racket_dir * racket_dist

        return JointState(
            base=base,
            hip=hip,
            shoulder=shoulder,
            l_shoulder=l_shoulder,
            r_shoulder=r_shoulder,
            neck=neck,
            head_center=head_center,
            l_knee=l_knee,
            l_ankle=l_ankle,
            r_knee=r_knee,
            r_ankle=r_ankle,
            l_elbow=l_elbow,
            l_wrist=l_wrist,
            r_elbow=r_elbow,
            r_wrist=r_wrist,
            racket_dir=racket_dir,
            racket_head_center=racket_head_center,
            neck_dir=torso_dir,
        )

    def build_mobject(self, base_pos: np.ndarray, pose: dict, facing: int = 1) -> VGroup:
        j = self.compute_joints(base_pos, pose, facing)
        s = self.scale
        sw = self.stroke_w * (0.86 + 0.14 * s)

        # Ground shadow scales slightly with jump height
        height_factor = max(0.45, 1.0 - max(0.0, pose["hip_dy"]) * 0.65)
        shadow = Ellipse(
            width=0.96 * s * height_factor,
            height=0.15 * s * height_factor,
            fill_color=INK_BLACK,
            fill_opacity=0.11 * height_factor,
            stroke_width=0,
        ).move_to(j.base + np.array([0.0, 0.02 * s, 0.0]))

        # Limbs
        l_leg1 = Line(j.hip, j.l_knee, color=INK_BLACK, stroke_width=sw)
        l_leg2 = Line(j.l_knee, j.l_ankle, color=INK_BLACK, stroke_width=sw)
        r_leg1 = Line(j.hip, j.r_knee, color=INK_BLACK, stroke_width=sw)
        r_leg2 = Line(j.r_knee, j.r_ankle, color=INK_BLACK, stroke_width=sw)

        l_arm1 = Line(j.l_shoulder, j.l_elbow, color=INK_BLACK, stroke_width=sw * 0.90)
        l_arm2 = Line(j.l_elbow, j.l_wrist, color=INK_BLACK, stroke_width=sw * 0.90)

        torso = Line(j.hip, j.shoulder, color=INK_BLACK, stroke_width=sw * 1.04)
        head = Circle(
            radius=self.bones.head_r * s,
            color=INK_BLACK,
            stroke_width=sw,
            fill_color=BG_COLOR,
            fill_opacity=1.0,
        ).move_to(j.head_center)

        r_arm1 = Line(j.r_shoulder, j.r_elbow, color=INK_BLACK, stroke_width=sw * 0.92)
        r_arm2 = Line(j.r_elbow, j.r_wrist, color=INK_BLACK, stroke_width=sw * 0.92)

        # Detailed badminton racket attached directly to r_wrist
        racket = build_badminton_racket(
            wrist_pos=j.r_wrist,
            racket_dir=j.racket_dir,
            scale=s,
            accent_color=self.accent_color,
            stroke_w=sw,
            bones=self.bones,
        )

        group = VGroup(
            shadow,
            l_leg1, l_leg2, r_leg1, r_leg2,
            l_arm1, l_arm2,
            torso,
            head,
            r_arm1, r_arm2,
            racket,
        )

        # Consistent Player B identity detail (minimalist headband + wristband)
        if self.accent_color:
            perp = np.array([-j.neck_dir[1], j.neck_dir[0], 0.0])
            band_c = j.head_center + j.neck_dir * (0.055 * s)
            headband = Line(
                band_c - perp * (self.bones.head_r * s * 0.92),
                band_c + perp * (self.bones.head_r * s * 0.92),
                color=self.accent_color,
                stroke_width=sw * 0.95,
            )
            group.add(headband)

        group.racket_head_center = j.racket_head_center
        return group

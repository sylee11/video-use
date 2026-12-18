"""
v3/rig.py — Upgraded V3 Stickman Rig with Continuous Facing, Hip + Shoulder Rotation,
and Athletic Weight-Transfer Poses (split_step, miss_reach, smash, dive_save).
"""

from dataclasses import dataclass
import math
import numpy as np
from manim import Circle, Ellipse, Line, VGroup

from v2.rig import BoneProportions, JointState, POSES_V2
from v3 import BG_COLOR, INK_BLACK
from v3.objects import build_badminton_racket_v3


V3_BONES = BoneProportions(
    head_r=0.205,
    neck_len=0.065,
    torso_len=0.72,
    shoulder_half_w=0.085,
    upper_arm=0.35,
    forearm=0.33,
    thigh=0.44,
    shin=0.44,
    hip_base_h=0.85,
    racket_handle=0.16,
    racket_shaft=0.28,
    racket_head_h=0.42,
    racket_head_w=0.30,
)

# Extend V2 pose library with hip_twist + new causal athletic poses
POSES_V3: dict[str, dict] = {}
for _name, _pose in POSES_V2.items():
    p = dict(_pose)
    # Default hip_twist follows torso twist at ~65% amplitude for natural counter-rotation
    p["hip_twist"] = round(p.get("twist", 0.3) * 0.65, 3)
    POSES_V3[_name] = p

# Refine smash rotation/acceleration to emphasize hip-before-shoulder kinetic chain!
POSES_V3["smash_prep"]["hip_twist"] = -0.60
POSES_V3["smash_jump"]["hip_twist"] = -0.70
POSES_V3["smash_rotate"]["hip_twist"] = 0.45   # Hips lead shoulders!
POSES_V3["smash_rotate"]["twist"] = 0.05
POSES_V3["smash_accel"]["hip_twist"] = 0.65
POSES_V3["smash_contact"]["hip_twist"] = 0.72

# New P1/P2 causal poses:
# 1. Split-step: brief athletic drop & wide stance right before opponent's contact
POSES_V3["split_step"] = dict(
    hip_dy=-0.27, lean=11.0, twist=0.25, hip_twist=0.15,
    l_thigh=-38.0, l_shin=-18.0, r_thigh=38.0, r_shin=18.0,
    l_uarm=-46.0, l_farm=-18.0, r_uarm=42.0, r_farm=86.0, wrist_ang=30.0,
)
# 2. Miss-reach: desperate lunge that falls just short of the winning shuttlecock
POSES_V3["miss_reach"] = dict(
    hip_dy=-0.46, lean=38.0, twist=0.68, hip_twist=0.50,
    l_thigh=-58.0, l_shin=-72.0, r_thigh=62.0, r_shin=10.0,
    l_uarm=-72.0, l_farm=-58.0, r_uarm=86.0, r_farm=98.0, wrist_ang=6.0,
)


def deg_vec_continuous(deg_from_down: float, length: float, facing_x: float) -> np.ndarray:
    """
    Smoothly projects limb angle using continuous `facing_x` in [-1.0, 1.0].
    Maintains athletic stance width (>= 0.62 horizontal projection) during turns
    while preserving exact 2D bone length `length` at every frame.
    """
    rad = math.radians(deg_from_down)
    sign = 1.0 if facing_x >= 0.0 else -1.0
    fx = sign * (0.62 + 0.38 * min(1.0, abs(facing_x)))
    vx = fx * math.sin(rad)
    vy = -math.cos(rad)
    norm = math.hypot(vx, vy) + 1e-6
    return np.array([vx / norm * length, vy / norm * length, 0.0])


class StickmanRigV3:
    """Shared V3 character rig with continuous facing, hip+shoulder rotation, and bone invariants."""

    def __init__(
        self,
        scale: float = 1.0,
        accent_color: str | None = None,
        stroke_w: float = 5.4,
        bones: BoneProportions = V3_BONES,
    ):
        self.scale = scale
        self.accent_color = accent_color
        self.stroke_w = stroke_w
        self.bones = bones

    def compute_joints(self, base_pos: np.ndarray, pose: dict, facing_x: float = 1.0) -> JointState:
        s = self.scale
        b = self.bones
        base = np.array([float(base_pos[0]), float(base_pos[1]), 0.0])
        hip = base + np.array([0.0, (b.hip_base_h + pose["hip_dy"]) * s, 0.0])

        # Torso & head (constant torso_len)
        lean_rad = math.radians(pose["lean"])
        fx_lean = max(-1.0, min(1.0, facing_x))
        tx = fx_lean * math.sin(lean_rad)
        ty = math.cos(lean_rad)
        tn = math.hypot(tx, ty) + 1e-6
        torso_dir = np.array([tx / tn, ty / tn, 0.0])

        shoulder = hip + torso_dir * (b.torso_len * s)
        neck = shoulder + torso_dir * (b.neck_len * s)
        head_center = neck + torso_dir * (b.head_r * s)

        # 2.5D shoulder & hip twist offsets (kinetic chain visibility!)
        perp = np.array([torso_dir[1], -torso_dir[0], 0.0])
        sh_off = perp * (b.shoulder_half_w * s * pose.get("twist", 0.3) * fx_lean)
        hip_off = perp * (0.055 * s * pose.get("hip_twist", 0.2) * fx_lean)

        l_shoulder = shoulder - sh_off
        r_shoulder = shoulder + sh_off
        l_hip = hip - hip_off
        r_hip = hip + hip_off

        # Legs (exact constant thigh & shin lengths)
        l_knee = l_hip + deg_vec_continuous(pose["l_thigh"], b.thigh * s, facing_x)
        l_ankle = l_knee + deg_vec_continuous(pose["l_shin"], b.shin * s, facing_x)
        r_knee = r_hip + deg_vec_continuous(pose["r_thigh"], b.thigh * s, facing_x)
        r_ankle = r_knee + deg_vec_continuous(pose["r_shin"], b.shin * s, facing_x)

        # Arms (exact constant upper_arm & forearm lengths)
        l_elbow = l_shoulder + deg_vec_continuous(pose["l_uarm"], b.upper_arm * s, facing_x)
        l_wrist = l_elbow + deg_vec_continuous(pose["l_farm"], b.forearm * s, facing_x)
        r_elbow = r_shoulder + deg_vec_continuous(pose["r_uarm"], b.upper_arm * s, facing_x)
        r_wrist = r_elbow + deg_vec_continuous(pose["r_farm"], b.forearm * s, facing_x)

        # Racket direction locked to wrist
        racket_deg = pose["r_farm"] + pose["wrist_ang"]
        racket_dir = deg_vec_continuous(racket_deg, 1.0, facing_x)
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

    def build_mobject(self, base_pos: np.ndarray, pose: dict, facing_x: float = 1.0) -> VGroup:
        j = self.compute_joints(base_pos, pose, facing_x)
        s = self.scale
        sw = self.stroke_w * (0.86 + 0.14 * s)

        height_factor = max(0.45, 1.0 - max(0.0, pose["hip_dy"]) * 0.65)
        shadow = Ellipse(
            width=0.98 * s * height_factor,
            height=0.15 * s * height_factor,
            fill_color=INK_BLACK,
            fill_opacity=0.12 * height_factor,
            stroke_width=0,
        ).move_to(j.base + np.array([0.0, 0.02 * s, 0.0]))

        # Subtle hip & shoulder bars for readable 2.5D rotation
        l_leg1 = Line(j.hip, j.l_knee, color=INK_BLACK, stroke_width=sw)
        l_leg2 = Line(j.l_knee, j.l_ankle, color=INK_BLACK, stroke_width=sw)
        r_leg1 = Line(j.hip, j.r_knee, color=INK_BLACK, stroke_width=sw)
        r_leg2 = Line(j.r_knee, j.r_ankle, color=INK_BLACK, stroke_width=sw)

        l_arm1 = Line(j.l_shoulder, j.l_elbow, color=INK_BLACK, stroke_width=sw * 0.90)
        l_arm2 = Line(j.l_elbow, j.l_wrist, color=INK_BLACK, stroke_width=sw * 0.90)

        torso = Line(j.hip, j.shoulder, color=INK_BLACK, stroke_width=sw * 1.05)
        head = Circle(
            radius=self.bones.head_r * s,
            color=INK_BLACK,
            stroke_width=sw,
            fill_color=BG_COLOR,
            fill_opacity=1.0,
        ).move_to(j.head_center)

        r_arm1 = Line(j.r_shoulder, j.r_elbow, color=INK_BLACK, stroke_width=sw * 0.92)
        r_arm2 = Line(j.r_elbow, j.r_wrist, color=INK_BLACK, stroke_width=sw * 0.92)

        racket = build_badminton_racket_v3(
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

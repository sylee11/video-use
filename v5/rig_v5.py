"""
v5/rig_v5.py — High-Contrast Arena Stickman Rig, V5 Racket/Shuttle & Doubles Controller.

Reuses 100% of V3 bone proportions, continuous facing_x, hip/shoulder twist,
2.5D ShuttlePhysics, and Doubles Rotation — styled cleanly for the V5 Pro Teal Arena.
"""

import math
import numpy as np
from manim import Circle, Ellipse, Line, Polygon, Text, VGroup, WHITE, BOLD

from v3.doubles_controller import DoublesMatchController
from v3.objects import build_impact_burst, build_speed_lines
from v3.rig import POSES_V3, StickmanRigV3, V3_BONES
from v5.theme import PALETTE

# Add authentic loser reaction pose (exhausted hands-on-knees slump)
POSES_V5 = dict(POSES_V3)
POSES_V5["defeat_slump"] = dict(
    hip_dy=-0.24, lean=36.0, twist=0.15, hip_twist=0.10,
    l_thigh=-24.0, l_shin=-16.0, r_thigh=26.0, r_shin=10.0,
    l_uarm=18.0, l_farm=8.0, r_uarm=24.0, r_farm=10.0, wrist_ang=-20.0,
)
# Register in POSES_V3 so CausalTrack can look it up seamlessly
POSES_V3["defeat_slump"] = POSES_V5["defeat_slump"]


def build_racket_v5(
    wrist_pos: np.ndarray,
    racket_dir: np.ndarray,
    scale: float = 1.0,
    accent_color: str | None = None,
    stroke_w: float = 5.2,
    bones=V3_BONES,
) -> VGroup:
    """4-part high-contrast badminton racket for the V5 Teal Arena."""
    p = PALETTE
    d = racket_dir / (np.linalg.norm(racket_dir) + 1e-6)
    perp = np.array([-d[1], d[0], 0.0])
    s = scale

    handle_len = bones.racket_handle * s
    shaft_len = bones.racket_shaft * s
    head_h = bones.racket_head_h * s
    head_w = bones.racket_head_w * s

    rim_col = accent_color if accent_color else p.stick_ink

    handle_start = wrist_pos - d * (0.04 * s)
    handle_end = wrist_pos + d * handle_len
    handle = Line(handle_start, handle_end, color=p.stick_head_fill, stroke_width=stroke_w * 1.45)
    grip_wrap = Line(handle_start + d * (0.02 * s), handle_end - d * (0.02 * s), color=rim_col, stroke_width=stroke_w * 0.72)

    throat_pt = handle_end + d * shaft_len
    shaft = Line(handle_end, throat_pt, color=p.stick_ink, stroke_width=stroke_w * 0.52)
    t_left = Line(throat_pt, throat_pt + d * (0.075 * s) - perp * (0.055 * s), color=p.stick_ink, stroke_width=stroke_w * 0.48)
    t_right = Line(throat_pt, throat_pt + d * (0.075 * s) + perp * (0.055 * s), color=p.stick_ink, stroke_width=stroke_w * 0.48)

    head_center = throat_pt + d * (head_h * 0.52)
    angle_rad = math.atan2(d[1], d[0]) - math.pi / 2.0

    frame = Ellipse(
        width=head_w, height=head_h,
        color=rim_col, stroke_width=stroke_w * 0.78,
        fill_color=p.stick_ink, fill_opacity=0.12,
    )
    frame.rotate(angle_rad)
    frame.move_to(head_center)

    strings = VGroup()
    for frac in (-0.30, 0.0, 0.30):
        cf = math.sqrt(max(0.05, 1.0 - (frac * 2.0) ** 2))
        hl = head_h * 0.45 * cf
        c_lon = head_center + perp * (frac * head_w)
        strings.add(Line(c_lon - d * hl, c_lon + d * hl, color=p.stick_ink, stroke_width=1.15, stroke_opacity=0.52))
        hw = head_w * 0.45 * cf
        c_lat = head_center + d * (frac * head_h)
        strings.add(Line(c_lat - perp * hw, c_lat + perp * hw, color=p.stick_ink, stroke_width=1.15, stroke_opacity=0.52))

    return VGroup(strings, t_left, t_right, shaft, handle, grip_wrap, frame)


def build_shuttlecock_v5(pos: np.ndarray, vel_vec: np.ndarray | None = None, scale: float = 1.32) -> VGroup:
    """Bright white shuttlecock with gold cork accent — pops on both Teal court & Navy stands!"""
    p = PALETTE
    s = scale
    cork = Circle(radius=0.084 * s, color=p.shuttle_outline, fill_color=p.shuttle_cork, fill_opacity=1.0, stroke_width=1.8)
    skirt = Polygon(
        np.array([-0.070 * s, 0.048 * s, 0.0]),
        np.array([-0.168 * s, 0.290 * s, 0.0]),
        np.array([0.168 * s, 0.290 * s, 0.0]),
        np.array([0.070 * s, 0.048 * s, 0.0]),
        color=p.shuttle_outline,
        stroke_width=2.0,
        fill_color=p.shuttle_feather,
        fill_opacity=1.0,
    )
    rib_l = Line(np.array([-0.035 * s, 0.052 * s, 0.0]), np.array([-0.085 * s, 0.282 * s, 0.0]), color=p.shuttle_outline, stroke_width=1.1, stroke_opacity=0.55)
    rib_r = Line(np.array([0.035 * s, 0.052 * s, 0.0]), np.array([0.085 * s, 0.282 * s, 0.0]), color=p.shuttle_outline, stroke_width=1.1, stroke_opacity=0.55)

    shuttle = VGroup(skirt, rib_l, rib_r, cork)
    if vel_vec is not None and np.linalg.norm(vel_vec[:2]) > 1e-4:
        ang = math.atan2(vel_vec[1], vel_vec[0]) + math.pi / 2.0
        shuttle.rotate(ang, about_point=np.zeros(3))
    shuttle.move_to(pos)
    return shuttle


class StickmanRigV5(StickmanRigV3):
    """High-contrast white stickman with team accent headband & racket on Teal Arena."""

    def build_mobject(self, base_pos: np.ndarray, pose: dict, facing_x: float = 1.0) -> VGroup:
        p = PALETTE
        j = self.compute_joints(base_pos, pose, facing_x)
        s = self.scale
        sw = self.stroke_w * (0.86 + 0.14 * s)

        height_factor = max(0.45, 1.0 - max(0.0, pose["hip_dy"]) * 0.65)
        shadow = Ellipse(
            width=1.02 * s * height_factor,
            height=0.17 * s * height_factor,
            fill_color=p.court_shadow,
            fill_opacity=0.34 * height_factor,
            stroke_width=0,
        ).move_to(j.base + np.array([0.0, 0.02 * s, 0.0]))

        # Crisp white limbs with subtle dark inner torso accent for readability
        l_leg1 = Line(j.hip, j.l_knee, color=p.stick_ink, stroke_width=sw)
        l_leg2 = Line(j.l_knee, j.l_ankle, color=p.stick_ink, stroke_width=sw)
        r_leg1 = Line(j.hip, j.r_knee, color=p.stick_ink, stroke_width=sw)
        r_leg2 = Line(j.r_knee, j.r_ankle, color=p.stick_ink, stroke_width=sw)

        l_arm1 = Line(j.l_shoulder, j.l_elbow, color=p.stick_ink, stroke_width=sw * 0.90)
        l_arm2 = Line(j.l_elbow, j.l_wrist, color=p.stick_ink, stroke_width=sw * 0.90)

        torso = Line(j.hip, j.shoulder, color=p.stick_ink, stroke_width=sw * 1.08)
        head = Circle(
            radius=self.bones.head_r * s,
            color=p.stick_ink,
            stroke_width=sw,
            fill_color=p.stick_head_fill,
            fill_opacity=1.0,
        ).move_to(j.head_center)

        r_arm1 = Line(j.r_shoulder, j.r_elbow, color=p.stick_ink, stroke_width=sw * 0.92)
        r_arm2 = Line(j.r_elbow, j.r_wrist, color=p.stick_ink, stroke_width=sw * 0.92)

        racket = build_racket_v5(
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
                stroke_width=sw * 1.0,
            )
            group.add(headband)

        group.racket_head_center = j.racket_head_center
        return group


class DoublesMatchControllerV5(DoublesMatchController):
    """V5 Arena-styled Doubles Controller with 2.5D shadow + controlled impact flash."""

    def build_shuttle_and_vfx(self, t_sim: float) -> VGroup:
        p = PALETTE
        group = VGroup()
        pos, vel, seg, status = self.physics.state_at(t_sim)
        g_pos, z_height = self.physics.shadow_at(t_sim)

        # 0. Crisp dark-teal court shadow (makes 2.5D height crystal-clear on Teal surface!)
        sh_factor = max(0.35, 1.0 - min(3.5, z_height) * 0.18)
        shuttle_shadow = Ellipse(
            width=0.36 * sh_factor,
            height=0.12 * sh_factor,
            fill_color=p.court_shadow,
            fill_opacity=0.38 * sh_factor,
            stroke_width=0,
        ).move_to(g_pos)
        group.add(shuttle_shadow)

        # 1. Motion trail UNDERNEATH shuttlecock
        if seg is not None and status == "IN_PLAY":
            t_dur = 0.28 if seg.is_smash else 0.16
            pts = self.physics.trail_points(t_sim, duration=t_dur, n_samples=10)
            if len(pts) >= 2:
                t_col = p.vfx_gold if seg.is_smash else p.vfx_trail_soft
                max_w = 5.4 if seg.is_smash else 3.2
                for i in range(len(pts) - 1):
                    frac = (i + 1) / (len(pts) - 1)
                    group.add(Line(pts[i], pts[i + 1], color=t_col, stroke_width=max_w * frac, stroke_opacity=0.52 * frac))

            if seg.is_smash:
                u = (t_sim - seg.t_start) / max(1e-6, seg.t_end - seg.t_start)
                op = math.sin(min(1.0, u * 1.35) * math.pi)
                group.add(build_speed_lines(seg.p_end - seg.p_start, (seg.p_start + seg.p_end) * 0.5, op, color=p.vfx_gold, n_lines=8))

        # 2. Controlled impact flash, pinpoint contact spark & burst at exact contact (P3/P4)
        for f_seg in self.physics.segments:
            dt = t_sim - f_seg.t_start
            # Crisp pinpoint white-gold contact spark on EVERY hit so contact point is unmistakable
            if 0.0 <= dt <= 0.09:
                sp_prog = dt / 0.09
                spark_col = p.vfx_gold if (f_seg.is_smash or f_seg.is_dive_save) else WHITE
                group.add(
                    Circle(
                        radius=0.17 * (1.0 - 0.55 * sp_prog),
                        fill_color=spark_col,
                        fill_opacity=0.95 * (1.0 - sp_prog),
                        stroke_color=WHITE,
                        stroke_width=1.8 * (1.0 - sp_prog),
                    ).move_to(f_seg.p_start)
                )
            if f_seg.is_smash and 0.0 <= dt <= 0.38:
                # Brief soft white spotlight impact flash (first 120ms)
                if dt <= 0.12:
                    flash_op = 0.32 * (1.0 - dt / 0.12)
                    group.add(Circle(radius=0.75 + dt * 3.5, fill_color=WHITE, fill_opacity=flash_op, stroke_width=0).move_to(f_seg.p_start))
                group.add(build_impact_burst(f_seg.p_start, dt / 0.38, color=p.vfx_gold, max_radius=1.10, n_rays=12))
            elif f_seg.is_dive_save and 0.0 <= dt <= 0.40:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.40, color=p.team_b_accent, max_radius=0.88, n_rays=8))
            elif 0.0 <= dt <= 0.16:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.16, color=WHITE, max_radius=0.40, n_rays=6))

        # 3. Winning floor-touch visual proof ('IN' marker + golden-white ripple)
        last_seg = self.physics.segments[-1] if self.physics.segments else None
        if last_seg and last_seg.ends_on_floor and t_sim >= last_seg.t_end:
            dt_land = t_sim - last_seg.t_end
            if dt_land <= 1.1:
                pr = dt_land / 1.1
                group.add(
                    Circle(
                        radius=0.22 + 0.68 * pr,
                        color=p.vfx_gold,
                        stroke_width=4.0 * (1.0 - pr),
                        stroke_opacity=1.0 - pr,
                    ).move_to(last_seg.p_end)
                )
            if 0.10 <= dt_land <= 2.2:
                in_op = min(1.0, (dt_land - 0.10) / 0.25) * (1.0 if dt_land < 1.8 else max(0.0, (2.2 - dt_land) / 0.4))
                in_tag = Text("IN", font=p.mono_font, font_size=26, color=p.vfx_gold, weight=BOLD).set_opacity(in_op)
                in_tag.move_to(last_seg.p_end + np.array([0.0, 0.58, 0.0]))
                group.add(in_tag)

        # 4. Bright white shuttlecock ON TOP (mobile-readable size + subtle 2.5D height scaling)
        base_sh = 1.48 if (seg and seg.is_smash and status == "IN_PLAY") else 1.38
        sh_scale = base_sh * (1.0 + 0.045 * min(2.8, z_height))
        group.add(build_shuttlecock_v5(pos, vel, scale=sh_scale))
        return group

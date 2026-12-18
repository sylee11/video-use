"""
v3/doubles_controller.py — 4-Player Causal DoublesMatchController (2v2).

Extends V3 Singles architecture to full Men's/Women's/Mixed Doubles:
- 4 causal Player State Machines: Team A (A1, A2 — Near) vs Team B (B1, B2 — Far)
- Authentic Doubles Rotation:
    * Attacking team (on smash/clear): Front–Back formation (partner guards net)
    * Defending team (before opponent smash): Side-by-Side formation + synced split-step
- Automatic Y-sorted Z-order (farther players drawn first, nearer players on top)
- Exact racket-head Contact Detection + ShuttlePhysics double-bounce + Stylized Realistic Audio
"""

from dataclasses import dataclass
import math
import numpy as np
from manim import Circle, Ellipse, Line, Text, VGroup, BOLD

from v3 import ACCENT_GOLD, ACCENT_RED, INK_BLACK, MONO_FONT, SUBTLE_GRAY
from v3.audio_engine import AudioEvent
from v3.match_controller import CausalTrack, SlowMoWindow, TimeWarp, TrackPoint
from v3.objects import build_impact_burst, build_shuttlecock_v3, build_speed_lines
from v3.physics import FlightSegment, ShuttlePhysics
from v3.rig import StickmanRigV3


@dataclass
class DoublesShot:
    t_contact: float
    hitter: str                     # "A1", "A2", "B1", "B2"
    hitter_pos: tuple[float, float]
    hitter_facing: float
    shot_type: str                  # "clear", "lunge_right", "lunge_left", "defense_block", "smash", "dive_save"
    apex_boost: float = 1.4
    drag: float = 0.50
    # Optional explicit partner position at t_contact (auto-computed by doubles rotation if None)
    partner_pos: tuple[float, float] | None = None
    # Winning point ending on court floor:
    t_floor_land: float | None = None
    floor_pos: tuple[float, float] | None = None
    loser_diver: str | None = None  # Which defending player dives/misses
    loser_miss_pos: tuple[float, float] | None = None
    loser_miss_facing: float = 1.0


class DoublesMatchController:
    """Unified 4-player causal coordinator with authentic Doubles Rotation & Y-sorted Z-order."""

    TEAM_MAP = {"A1": "A", "A2": "A", "B1": "B", "B2": "B"}
    PARTNER_MAP = {"A1": "A2", "A2": "A1", "B1": "B2", "B2": "B1"}

    # Default Side-by-Side defending bases (realistic mid-court doubles stance)
    SIDE_BASE = {
        "A1": (-1.60, -3.35),
        "A2": (1.60,  -3.35),
        "B1": (-1.35,  2.75),
        "B2": (1.35,   2.75),
    }

    def __init__(
        self,
        rigs: dict[str, StickmanRigV3],
        shots: list[DoublesShot],
        sim_duration: float,
        slow_windows: list[SlowMoWindow] | None = None,
        initial_pos: dict[str, tuple[float, float]] | None = None,
    ):
        self.rigs = rigs
        self.shots = sorted(shots, key=lambda s: s.t_contact)
        self.sim_duration = sim_duration
        self.time_warp = TimeWarp(sim_duration, slow_windows)

        init = initial_pos or self.SIDE_BASE
        self.pts: dict[str, list[TrackPoint]] = {
            pid: [TrackPoint(0.0, init[pid], "ready", 1.0 if pid.startswith("A") else -1.0, "smooth")]
            for pid in ("A1", "A2", "B1", "B2")
        }

        self._compile_state_machines()
        self.tracks: dict[str, CausalTrack] = {
            pid: CausalTrack(self.rigs[pid], self.pts[pid]) for pid in ("A1", "A2", "B1", "B2")
        }
        self.physics = self._compile_shuttle_physics()

    def _next_hit_time(self, pid: str, after_idx: int) -> float:
        for nxt in self.shots[after_idx + 1 :]:
            if nxt.hitter == pid:
                return nxt.t_contact
        return self.sim_duration

    def _compile_state_machines(self):
        for idx, s in enumerate(self.shots):
            h = s.hitter
            partner = self.PARTNER_MAP[h]
            team = self.TEAM_MAP[h]
            opp_pair = ("B1", "B2") if team == "A" else ("A1", "A2")

            tc = s.t_contact
            x, y = s.hitter_pos
            f = s.hitter_facing
            bx, by = self.SIDE_BASE[h]
            next_same_t = self._next_hit_time(h, idx)

            # ── 1. HITTER BIOMECHANICS ───────────────────────────────────────
            if s.shot_type == "smash":
                self.pts[h].extend([
                    TrackPoint(tc - 1.10, (x - 0.12 * f, y - 0.15), "smash_prep",    f, "smooth"),
                    TrackPoint(tc - 0.68, (x - 0.06 * f, y - 0.08), "smash_jump",    f, "decel"),
                    TrackPoint(tc - 0.38, (x - 0.02 * f, y - 0.03), "smash_rotate",  f, "smooth"),
                    TrackPoint(tc - 0.16, (x,            y - 0.01), "smash_accel",   f, "accel"),
                    TrackPoint(tc,        (x,            y),        "smash_contact", f, "accel"),
                    TrackPoint(tc + 0.48, (x + 0.05 * f, y + 0.06), "smash_follow",  f, "decel"),
                    TrackPoint(tc + 0.92, (x + 0.08 * f, y + 0.10), "smash_land",    f, "decel"),
                    TrackPoint(min(tc + 1.45, next_same_t - 0.5), (x * 0.7, by), "smash_recover", f, "smooth"),
                ])
            elif s.shot_type == "dive_save":
                self.pts[h].extend([
                    TrackPoint(tc - 1.45, (x - 0.85 * f, y + 0.50), "dive_run",     f, "smooth"),
                    TrackPoint(tc - 1.00, (x - 0.50 * f, y + 0.25), "dive_plant",   f, "decel"),
                    TrackPoint(tc - 0.58, (x - 0.26 * f, y + 0.08), "dive_launch",  f, "accel"),
                    TrackPoint(tc - 0.22, (x - 0.07 * f, y + 0.02), "dive_reach",   f, "smooth"),
                    TrackPoint(tc,        (x,            y),        "dive_contact", f, "accel"),
                    TrackPoint(tc + 0.72, (x + 0.08 * f, y),        "dive_land",    f, "decel"),
                    TrackPoint(tc + 1.50, (bx,           by),       "dive_recover", -f, "smooth"),
                ])
            elif s.shot_type == "clear":
                self.pts[h].extend([
                    TrackPoint(max(0.0, tc - 0.42), (x, y), "overhead_prep",    f, "smooth"),
                    TrackPoint(tc,                  (x, y), "overhead_contact", f, "accel"),
                    TrackPoint(tc + 0.48, (x * 0.85, by),   "overhead_follow",  f, "decel"),
                ])
            elif s.shot_type == "defense_block":
                self.pts[h].extend([
                    TrackPoint(tc - 0.45, (x, y), "defense_low",   f, "smooth"),
                    TrackPoint(tc,        (x, y), "defense_block", f, "accel"),
                    TrackPoint(min(tc + 0.75, next_same_t - 0.45), (bx, by), "ready", f, "smooth"),
                ])
            else:
                pose_hit = "lunge_front" if s.shot_type == "lunge_right" else "lunge_left"
                self.pts[h].extend([
                    TrackPoint(max(0.0, tc - 0.65), ((x + bx) * 0.5, (y + by) * 0.5), "run_a", f, "smooth"),
                    TrackPoint(tc,                  (x, y), pose_hit, f, "decel"),
                    TrackPoint(min(tc + 0.75, next_same_t - 0.45), (bx, by), "ready", f, "smooth"),
                ])

            # ── 2. PARTNER DOUBLES ROTATION (True Full-Court Front-Back & Side-by-Side) ──────
            next_p_t = self._next_hit_time(partner, idx)
            if (next_p_t - tc) > 0.65:
                if s.partner_pos is not None:
                    px, py = s.partner_pos
                elif s.shot_type in ("smash", "clear"):
                    # Front-Back Attack: partner pushes tight to the net zone!
                    px = -0.55 if x > 0 else 0.55
                    py = -0.95 if team == "A" else 1.15
                elif (team == "A" and y > -1.5) or (team == "B" and y < 1.7):
                    # Hitter is tight at the net -> partner drops deep to cover back court!
                    px = -0.60 if x > 0 else 0.60
                    py = -4.25 if team == "A" else 3.85
                else:
                    # Stay balanced opposite lane
                    px, py = self.SIDE_BASE[partner]
                    if abs(px - x) < 1.1:
                        px = -1.55 if x >= 0 else 1.55
                p_pose = "ready" if s.shot_type in ("smash", "clear") else "split_step"
                self.pts[partner].append(TrackPoint(tc, (px, py), p_pose, f, "smooth"))

            # ── 3. OPPONENT PAIR CAUSAL REACTION (Side-by-Side Defense + Split-Step) ─────────
            next_shot = self.shots[idx + 1] if idx + 1 < len(self.shots) else None
            if s.floor_pos is not None and s.t_floor_land is not None:
                # Winning point! One defender dives & misses, partner lunges/watches IN!
                diver = s.loser_diver or opp_pair[0]
                other = self.PARTNER_MAP[diver]
                mx, my = s.loser_miss_pos if s.loser_miss_pos else (s.floor_pos[0] * 0.65, s.floor_pos[1])
                mf = s.loser_miss_facing
                obx, oby = self.SIDE_BASE[diver]
                self.pts[diver].extend([
                    TrackPoint(tc - 0.12, (obx, oby), "defense_low", mf, "smooth"),
                    TrackPoint(s.t_floor_land - 0.25, ((obx + mx) * 0.5, (oby + my) * 0.5), "dive_launch", mf, "accel"),
                    TrackPoint(s.t_floor_land + 0.05, (mx, my), "dive_reach", mf, "decel"),
                    TrackPoint(s.t_floor_land + 1.15, (mx * 0.90, my), "dive_land", mf, "smooth"),
                    TrackPoint(self.sim_duration,     (mx * 0.85, my), "standing",  mf, "smooth"),
                ])
                # Partner of diver reacts with defense -> standing
                ox, oy = self.SIDE_BASE[other]
                self.pts[other].extend([
                    TrackPoint(tc - 0.12, (ox, oy), "defense_low", -mf, "smooth"),
                    TrackPoint(s.t_floor_land + 0.2, (ox * 0.85, oy), "ready", -mf, "smooth"),
                    TrackPoint(self.sim_duration,    (ox * 0.85, oy), "standing", -mf, "smooth"),
                ])
                # Winning pair settles smoothly to standing
                self.pts[h].append(TrackPoint(self.sim_duration, (x * 0.7, by), "standing", f, "smooth"))
                self.pts[partner].append(TrackPoint(self.sim_duration, (self.SIDE_BASE[partner][0] * 0.7, -1.6 if team == "A" else 1.6), "standing", f, "smooth"))
            else:
                # Normal rally reaction: both opponents drop into side-by-side defense/split-step
                for op in opp_pair:
                    if next_shot and next_shot.hitter == op and next_shot.shot_type in ("dive_save", "smash"):
                        continue
                    if (self._next_hit_time(op, idx) - tc) > 0.75:
                        ox, oy = self.SIDE_BASE[op]
                        op_pose = "defense_low" if s.shot_type == "smash" else "split_step"
                        self.pts[op].append(TrackPoint(max(0.05, tc - 0.10), (ox, oy), op_pose, -f, "smooth"))

    def _compile_shuttle_physics(self) -> ShuttlePhysics:
        segments: list[FlightSegment] = []
        for idx, s in enumerate(self.shots):
            p_start = self.tracks[s.hitter].racket_head_at(s.t_contact)
            g_start_pos, _, _ = self.tracks[s.hitter].sample(s.t_contact)
            g_start = np.array([p_start[0], g_start_pos[1], 0.0])
            if s.floor_pos is not None and s.t_floor_land is not None:
                p_end = np.array([s.floor_pos[0], s.floor_pos[1], 0.0])
                g_end = p_end.copy()
                t_end = s.t_floor_land
                ends_on_floor = True
            elif idx + 1 < len(self.shots):
                nxt = self.shots[idx + 1]
                p_end = self.tracks[nxt.hitter].racket_head_at(nxt.t_contact)
                g_end_pos, _, _ = self.tracks[nxt.hitter].sample(nxt.t_contact)
                g_end = np.array([p_end[0], g_end_pos[1], 0.0])
                t_end = nxt.t_contact
                ends_on_floor = False
            else:
                p_end = np.array([0.0, -2.5 if s.hitter.startswith("B") else 2.5, 0.0])
                g_end = p_end.copy()
                t_end = self.sim_duration
                ends_on_floor = False

            segments.append(
                FlightSegment(
                    t_start=s.t_contact,
                    t_end=t_end,
                    p_start=p_start,
                    p_end=p_end,
                    apex_boost=s.apex_boost,
                    drag=s.drag,
                    is_smash=(s.shot_type == "smash"),
                    is_dive_save=(s.shot_type == "dive_save"),
                    ends_on_floor=ends_on_floor,
                    ground_start=g_start,
                    ground_end=g_end,
                )
            )
        return ShuttlePhysics(segments)

    def build_players_z_sorted(self, t_sim: float) -> VGroup:
        """Render all 4 players sorted by Y descending (farther drawn first, nearer on top)."""
        items = []
        for pid, track in self.tracks.items():
            pos, pose, fx = track.sample(t_sim)
            mob = track.rig.build_mobject(pos, pose, fx)
            items.append((float(pos[1]), mob))
        items.sort(key=lambda pair: pair[0], reverse=True)
        return VGroup(*[m for _, m in items])

    def build_shuttle_and_vfx(self, t_sim: float) -> VGroup:
        group = VGroup()
        pos, vel, seg, status = self.physics.state_at(t_sim)
        g_pos, z_height = self.physics.shadow_at(t_sim)

        # 0. Subtle 2.5D ground shadow on court plane (makes clear vs drop vs smash height unmistakable!)
        sh_factor = max(0.35, 1.0 - min(3.5, z_height) * 0.18)
        shuttle_shadow = Ellipse(
            width=0.34 * sh_factor,
            height=0.11 * sh_factor,
            fill_color=INK_BLACK,
            fill_opacity=0.22 * sh_factor,
            stroke_width=0,
        ).move_to(g_pos)
        group.add(shuttle_shadow)

        if seg is not None and status == "IN_PLAY":
            t_dur = 0.30 if seg.is_smash else 0.18
            pts = self.physics.trail_points(t_sim, duration=t_dur, n_samples=10)
            if len(pts) >= 2:
                t_col = ACCENT_RED if seg.is_smash else (INK_BLACK if seg.is_dive_save else SUBTLE_GRAY)
                max_w = 5.6 if seg.is_smash else 3.4
                for i in range(len(pts) - 1):
                    frac = (i + 1) / (len(pts) - 1)
                    group.add(Line(pts[i], pts[i + 1], color=t_col, stroke_width=max_w * frac, stroke_opacity=0.50 * frac))

            if seg.is_smash:
                u = (t_sim - seg.t_start) / max(1e-6, seg.t_end - seg.t_start)
                op = math.sin(min(1.0, u * 1.35) * math.pi)
                group.add(build_speed_lines(seg.p_end - seg.p_start, (seg.p_start + seg.p_end) * 0.5, op, color=ACCENT_GOLD, n_lines=9))

        for f_seg in self.physics.segments:
            dt = t_sim - f_seg.t_start
            if f_seg.is_smash and 0.0 <= dt <= 0.40:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.40, color=ACCENT_RED, max_radius=1.12, n_rays=12))
            elif f_seg.is_dive_save and 0.0 <= dt <= 0.42:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.42, color=ACCENT_RED, max_radius=0.88, n_rays=8))
            elif 0.0 <= dt <= 0.18:
                group.add(build_impact_burst(f_seg.p_start, dt / 0.18, color=INK_BLACK, max_radius=0.42, n_rays=6))

        last_seg = self.physics.segments[-1] if self.physics.segments else None
        if last_seg and last_seg.ends_on_floor and t_sim >= last_seg.t_end:
            dt_land = t_sim - last_seg.t_end
            if dt_land <= 1.1:
                p = dt_land / 1.1
                group.add(
                    Circle(
                        radius=0.20 + 0.65 * p,
                        color=ACCENT_RED,
                        stroke_width=3.8 * (1.0 - p),
                        stroke_opacity=1.0 - p,
                    ).move_to(last_seg.p_end)
                )
            if 0.10 <= dt_land <= 2.2:
                in_op = min(1.0, (dt_land - 0.10) / 0.25) * (1.0 if dt_land < 1.8 else max(0.0, (2.2 - dt_land) / 0.4))
                in_tag = Text("IN", font=MONO_FONT, font_size=24, color=ACCENT_RED, weight=BOLD)
                in_tag.set_opacity(in_op)
                in_tag.move_to(last_seg.p_end + np.array([0.0, 0.55, 0.0]))
                group.add(in_tag)

        base_sh = 1.38 if (seg and seg.is_smash and status == "IN_PLAY") else 1.28
        sh_scale = base_sh * (1.0 + 0.045 * min(2.8, z_height))
        group.add(build_shuttlecock_v3(pos, vel, scale=sh_scale))
        return group

    def extract_stylized_audio_events(self, scene_real_offset: float = 2.0) -> list[AudioEvent]:
        """Clean 4-layer Stylized Realistic Audio events synced frame-accurately via TimeWarp."""
        tw = self.time_warp
        events: list[AudioEvent] = []
        smash_n = 0

        for s in self.shots:
            tc_real = scene_real_offset + tw.sim_to_real(s.t_contact)
            pan = max(-0.55, min(0.55, s.hitter_pos[0] / 3.5))

            if s.shot_type == "smash":
                smash_n += 1
                events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact - 0.68), "PLAYER_JUMP", pan))
                events.append(AudioEvent(tc_real, "SMASH", pan, shot_type="smash"))
                events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact + 0.92), "PLAYER_LAND", pan))
                if smash_n >= 2 and s.t_floor_land is None:
                    events.append(AudioEvent(tc_real + 0.17, "CROWD_OOH", 0.0))
            elif s.shot_type == "dive_save":
                events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact - 1.00), "PLAYER_JUMP", pan))
                events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type="dive_save"))
                events.append(AudioEvent(tc_real + 0.17, "CROWD_OOH", 0.0))
                events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact + 0.72), "PLAYER_LAND", pan))
            elif s.shot_type == "clear":
                events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type="clear"))
            elif s.shot_type == "defense_block":
                events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type="defense_block"))
            else:
                st = "drop" if s.apex_boost <= 1.25 else "drive"
                events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type=st))

            if s.t_floor_land is not None and s.floor_pos is not None:
                t_land = scene_real_offset + tw.sim_to_real(s.t_floor_land)
                f_pan = max(-0.55, min(0.55, s.floor_pos[0] / 3.5))
                events.append(AudioEvent(t_land, "SHUTTLECOCK_LANDING", f_pan))
                events.append(AudioEvent(t_land + 0.42, "SHUTTLECOCK_LANDING", f_pan))
                events.append(AudioEvent(t_land + 0.22, "RALLY_END", 0.0))

        return sorted(events, key=lambda e: e.t)

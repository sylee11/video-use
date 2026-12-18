"""
v2/camera.py — Decoupled Camera Controller for 9:16 Vertical Framing.

Separates camera animation cleanly from character animation:
- Smooth Hermite interpolation of camera center & zoom scale
- Strict safe-area clamping so neither player nor shuttle is ever cropped
- Damped micro-shake synchronized to smash contact timestamps
"""

from dataclasses import dataclass
import math
import numpy as np

from v2.animation_engine import ease_val


@dataclass
class CameraKeyframe:
    t: float
    center: tuple[float, float] = (0.0, 0.0)
    zoom: float = 1.0  # 1.0 = full 9x16 frame, 0.82 = subtle zoom-in


@dataclass
class CameraShake:
    t_start: float
    duration: float = 0.28
    amplitude: float = 0.12
    freq: float = 28.0


class CameraController:
    """Safe-area clamped dynamic camera controller."""

    MIN_ZOOM = 0.80      # Never zoom closer than 80% of 9:16 frame
    MAX_OFFSET_X = 0.85  # Keep court sidelines visible
    MAX_OFFSET_Y = 1.45  # Keep both players & net readable

    def __init__(
        self,
        keyframes: list[CameraKeyframe],
        shakes: list[CameraShake] | None = None,
        base_width: float = 9.0,
    ):
        self.kfs = sorted(keyframes, key=lambda k: k.t)
        self.shakes = shakes or []
        self.base_width = base_width

    def evaluate(self, t: float) -> tuple[np.ndarray, float]:
        if not self.kfs:
            cx, cy, zoom = 0.0, 0.0, 1.0
        elif t <= self.kfs[0].t:
            cx, cy = self.kfs[0].center
            zoom = self.kfs[0].zoom
        elif t >= self.kfs[-1].t:
            cx, cy = self.kfs[-1].center
            zoom = self.kfs[-1].zoom
        else:
            cx, cy, zoom = 0.0, 0.0, 1.0
            for i in range(len(self.kfs) - 1):
                k1, k2 = self.kfs[i], self.kfs[i + 1]
                if k1.t <= t <= k2.t:
                    u = ease_val((t - k1.t) / max(1e-6, k2.t - k1.t), "smooth")
                    cx = k1.center[0] + (k2.center[0] - k1.center[0]) * u
                    cy = k1.center[1] + (k2.center[1] - k1.center[1]) * u
                    zoom = k1.zoom + (k2.zoom - k1.zoom) * u
                    break

        # Enforce 9:16 safe-area limits
        zoom = max(self.MIN_ZOOM, min(1.05, zoom))
        cx = max(-self.MAX_OFFSET_X, min(self.MAX_OFFSET_X, cx))
        cy = max(-self.MAX_OFFSET_Y, min(self.MAX_OFFSET_Y, cy))

        # Apply damped micro-shake at smash contact
        sx, sy = 0.0, 0.0
        for sh in self.shakes:
            dt = t - sh.t_start
            if 0.0 <= dt <= sh.duration:
                decay = math.exp(-5.5 * dt / sh.duration)
                sx += sh.amplitude * decay * math.sin(sh.freq * dt * math.pi)
                sy += sh.amplitude * 0.65 * decay * math.cos(sh.freq * 1.3 * dt * math.pi)

        return np.array([cx + sx, cy + sy, 0.0]), self.base_width * zoom

    def attach(self, camera_frame, time_tracker):
        """Attach decoupled updater to Manim MovingCameraScene.camera.frame."""
        def _update(frame):
            center, width = self.evaluate(time_tracker.get_value())
            frame.set_width(width)
            frame.move_to(center)
        camera_frame.add_updater(_update)
        return _update

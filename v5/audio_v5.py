"""
v5/audio_v5.py — Retention Audio V5: the V3 4-layer Stylized Realistic mix + an original, procedurally
synthesised music bed and a light crowd bed, shaped around the edit (hook, climaxes, win, ending).

Every sound here is generated in code (no third-party samples), except the optional real applause tail
that the V3 engine already loads.

Priority order is unchanged from prompt-sound.md: racket/shuttle > foley > ambience > crowd > music/cinematic.
The music is side-chain ducked under every hit, so contacts always read first.

Usage (from a render script):
    from v5.audio_v5 import RetentionAudioV5, MusicPlan
    plan = MusicPlan(bpm=128.0)
    plan.section(0.0, 3.75, "full")
    plan.riser(3.75, 5.6)
    plan.section(5.6, 7.5, "tick")
    plan.crash(7.5)
    ...
    RetentionAudioV5(applause_source_video="input/test2.mp4").render_v5(events, total_dur, wav, plan)

Then mux with loudnorm (see LOUDNORM_AF) to reach ~-14 LUFS with true peak <= -1 dBTP.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import os
import wave

import numpy as np

from v3.audio_engine import SR, AudioEvent, StylizedBadmintonAudio, _bp, _hp, _lp, _norm_rms, _subtle_room_reverb

# Loudness-normalised mux filter (single pass, true-peak aware). Re-check with ebur128 after muxing.
LOUDNORM_AF = "loudnorm=I=-14:TP=-2.0:LRA=11,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo"

# Instrument gains per section mode: kick, snare, hat, bass, arp, pad
_MODES = {
    "full":    (1.00, 1.00, 1.00, 1.00, 1.00, 0.00),
    "groove":  (0.75, 0.60, 0.80, 0.80, 0.55, 0.00),
    "victory": (0.70, 0.60, 0.75, 0.75, 0.70, 1.00),
    "tick":    (0.00, 0.00, 0.00, 0.00, 0.00, 0.00),
    "silent":  (0.00, 0.00, 0.00, 0.00, 0.00, 0.00),
}

# i - VI - III - VII in A minor (Am, F, C, G): root (bass) + triad
_CHORDS = [
    (110.00, (220.00, 261.63, 329.63)),   # Am
    (87.31,  (174.61, 220.00, 261.63)),   # F
    (130.81, (261.63, 329.63, 392.00)),   # C
    (98.00,  (196.00, 246.94, 293.66)),   # G
]


@dataclass
class MusicPlan:
    bpm: float = 128.0
    sections: list[tuple[float, float, str]] = field(default_factory=list)
    risers: list[tuple[float, float]] = field(default_factory=list)
    crashes: list[float] = field(default_factory=list)
    stingers: list[float] = field(default_factory=list)
    whooshes: list[float] = field(default_factory=list)
    crowd_swells: list[float] = field(default_factory=list)

    def section(self, t0: float, t1: float, mode: str) -> "MusicPlan":
        assert mode in _MODES, mode
        self.sections.append((t0, t1, mode))
        return self

    def riser(self, t0: float, t1: float) -> "MusicPlan":
        self.risers.append((t0, t1))
        return self

    def crash(self, t: float) -> "MusicPlan":
        self.crashes.append(t)
        return self

    def stinger(self, t: float) -> "MusicPlan":
        self.stingers.append(t)
        return self

    def whoosh(self, t: float) -> "MusicPlan":
        self.whooshes.append(t)
        return self

    def swell(self, t: float) -> "MusicPlan":
        self.crowd_swells.append(t)
        return self

    @property
    def beat(self) -> float:
        return 60.0 / self.bpm

    @property
    def bar(self) -> float:
        return 4.0 * self.beat


def _env(n: int, attack: float, decay: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.clip(t / max(attack, 1e-4), 0.0, 1.0) * np.exp(-t / max(decay, 1e-4))


class RetentionAudioV5(StylizedBadmintonAudio):
    """V3 4-layer mix + music bed + crowd bed + cinematic accents, all synthesised."""

    def __init__(self, applause_source_video: str | None = None, seed: int = 5050):
        super().__init__(applause_source_video)
        self.mrng = np.random.default_rng(seed)

    # ── instruments ─────────────────────────────────────────────────────────
    def _kick(self) -> np.ndarray:
        n = int(0.28 * SR)
        t = np.arange(n) / SR
        f = 48.0 + 72.0 * np.exp(-t / 0.035)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11)
        click = _bp(self.mrng.standard_normal(n), 1800.0, 5000.0) * np.exp(-t / 0.004) * 0.25
        return _hp(body + click, 38.0) * 0.55   # moderate low end (no heavy sub-bass)

    def _snare(self) -> np.ndarray:
        n = int(0.20 * SR)
        t = np.arange(n) / SR
        noise = _bp(self.mrng.standard_normal(n), 1200.0, 7000.0) * np.exp(-t / 0.06)
        tone = np.sin(2 * np.pi * 195.0 * t) * np.exp(-t / 0.04) * 0.35
        clap = np.zeros(n)
        for d in (0.0, 0.011, 0.022):  # layered clap flams
            k = int(d * SR)
            clap[k:] += _bp(self.mrng.standard_normal(n - k), 900.0, 3200.0) * np.exp(-np.arange(n - k) / SR / 0.02)
        return (noise * 0.55 + tone + clap * 0.35) * 0.42

    def _hat(self, open_: bool = False) -> np.ndarray:
        n = int((0.12 if open_ else 0.045) * SR)
        t = np.arange(n) / SR
        return _hp(self.mrng.standard_normal(n), 7500.0, order=3) * np.exp(-t / (0.05 if open_ else 0.012)) * 0.22

    def _bass(self, f0: float, dur: float) -> np.ndarray:
        n = int(dur * SR)
        t = np.arange(n) / SR
        sig = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3, 4))
        return _lp(sig, 700.0) * _env(n, 0.004, dur * 0.55) * 0.30

    def _pluck(self, f0: float, dur: float) -> np.ndarray:
        n = int(dur * SR)
        t = np.arange(n) / SR
        sig = np.sin(2 * np.pi * f0 * t) + 0.45 * np.sin(2 * np.pi * 2 * f0 * t) + 0.18 * np.sin(2 * np.pi * 3 * f0 * t)
        return sig * _env(n, 0.003, 0.09) * 0.16

    def _pad_chord(self, freqs: tuple[float, ...], dur: float) -> np.ndarray:
        n = int(dur * SR)
        t = np.arange(n) / SR
        sig = np.zeros(n)
        for f in freqs:
            for det in (-0.004, 0.0, 0.004):
                ff = f * (1.0 + det)
                sig += sum(np.sin(2 * np.pi * ff * k * t) / (k * 1.6) for k in (1, 2, 3))
        env = np.clip(t / 0.03, 0.0, 1.0) * np.exp(-t / (dur * 0.45))
        return _lp(sig, 3200.0) * env * 0.035

    def _crash_clip(self) -> np.ndarray:
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        return _hp(self.mrng.standard_normal(n), 4200.0, order=2) * np.exp(-t / 0.45) * 0.16

    def _riser_clip(self, dur: float) -> np.ndarray:
        n = int(dur * SR)
        t = np.arange(n) / SR
        u = t / dur
        noise = self.mrng.standard_normal(n)
        # crossfade a low band into a high band = upward filter sweep
        sweep = _bp(noise, 400.0, 1500.0) * (1.0 - u) + _bp(noise, 2500.0, 9000.0) * u
        tone = np.sin(2 * np.pi * np.cumsum(220.0 + 660.0 * u ** 2) / SR) * 0.25
        out = (sweep * 0.6 + tone) * (u ** 1.6) * 0.20
        # snare roll accelerating from 1/8 to 1/32 notes over the riser
        roll = np.zeros(n)
        tt, step = 0.0, dur / 8.0
        while tt < dur:
            k = int(tt * SR)
            hit = self._snare()[: n - k] * (0.15 + 0.6 * (tt / dur))
            roll[k:k + len(hit)] += hit
            tt += step
            step = max(0.045, step * 0.82)
        return out + roll * 0.55

    def _tick_clip(self) -> np.ndarray:
        n = int(0.05 * SR)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1850.0 * t) * np.exp(-t / 0.006) + _hp(self.mrng.standard_normal(n), 5000.0) * np.exp(-t / 0.003) * 0.4) * 0.38

    def _tension_drone(self, dur: float) -> np.ndarray:
        """Suspense bed for freeze-frames: high A/Bb rub with tremolo + a rising air swell (no low end)."""
        n = int(dur * SR)
        t = np.arange(n) / SR
        u = t / dur
        trem = 0.75 + 0.25 * np.sin(2 * np.pi * 7.0 * t)
        tone = (np.sin(2 * np.pi * 880.0 * t) + 0.8 * np.sin(2 * np.pi * 932.33 * t) + 0.35 * np.sin(2 * np.pi * 440.0 * t)) * trem
        air = _bp(self.mrng.standard_normal(n), 2000.0, 8000.0) * u ** 2
        env = np.clip(t / 0.08, 0.0, 1.0) * np.clip((dur - t) / 0.05, 0.0, 1.0)
        return (tone * 0.045 + air * 0.10) * env

    def _whoosh_clip(self) -> np.ndarray:
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        u = t / 0.45
        noise = self.mrng.standard_normal(n)
        sig = _bp(noise, 300.0, 1200.0) * (1.0 - u) + _bp(noise, 1500.0, 6000.0) * u
        return sig * np.sin(np.pi * u) ** 2 * 0.22

    def _stinger_clip(self) -> np.ndarray:
        # Bright A-major lift: A3 -> A major chord, brassy saw stack
        dur = 1.6
        n = int(dur * SR)
        t = np.arange(n) / SR
        sig = np.zeros(n)
        for f in (220.00, 277.18, 329.63, 440.00):
            sig += sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 7))
        env = np.clip(t / 0.02, 0.0, 1.0) * np.exp(-t / 0.7)
        return _lp(sig, 4200.0) * env * 0.07

    # ── music bed ───────────────────────────────────────────────────────────
    def _gain_curve(self, plan: MusicPlan, n: int, idx: int) -> np.ndarray:
        g = np.zeros(n)
        for t0, t1, mode in plan.sections:
            a, b = int(t0 * SR), min(n, int(t1 * SR))
            if b > a:
                g[a:b] = _MODES[mode][idx]
        # 25 ms smoothing to avoid clicks on section changes
        k = int(0.025 * SR)
        return np.convolve(g, np.ones(k) / k, mode="same")

    def _build_music(self, plan: MusicPlan, total: float) -> np.ndarray:
        n = int(total * SR)
        beat = plan.beat
        tracks = {name: np.zeros(n) for name in ("kick", "snare", "hat", "bass", "arp", "pad")}

        def put(buf: np.ndarray, clip: np.ndarray, ts: float):
            a = int(ts * SR)
            if a >= n or a < 0:
                return
            b = min(n, a + len(clip))
            buf[a:b] += clip[: b - a]

        n_beats = int(total / beat) + 2
        for bi in range(n_beats):
            tb = bi * beat
            bar_i = bi // 4
            root, triad = _CHORDS[bar_i % 4]
            pos = bi % 4
            put(tracks["kick"], self._kick(), tb)
            if pos in (1, 3):
                put(tracks["snare"], self._snare(), tb)
            put(tracks["hat"], self._hat(), tb + beat * 0.5)
            if pos == 3:
                put(tracks["hat"], self._hat(open_=True), tb + beat * 0.75)
            for e in (0.0, 0.5):  # 8th-note bass, octave jump on the off-beat
                put(tracks["bass"], self._bass(root * (2.0 if e else 1.0), beat * 0.48), tb + beat * e)
            arp = (triad[0] * 2, triad[1] * 2, triad[2] * 2, triad[1] * 2)
            for s in range(4):  # 16th-note arp
                put(tracks["arp"], self._pluck(arp[(pos * 4 + s) % 4], beat * 0.24), tb + beat * 0.25 * s)
            if pos == 0:
                put(tracks["pad"], self._pad_chord(triad, plan.bar), tb)

        mix = np.zeros(n)
        for idx, name in enumerate(("kick", "snare", "hat", "bass", "arp", "pad")):
            mix += tracks[name] * self._gain_curve(plan, n, idx)

        # tick sections: 8th-note clock ticks
        for t0, t1, mode in plan.sections:
            if mode == "tick":
                tt = t0
                while tt < t1:
                    put(mix, self._tick_clip(), tt)
                    tt += beat * 0.5
                put(mix, self._tension_drone(t1 - t0), t0)
        for t0, t1 in plan.risers:
            put(mix, self._riser_clip(t1 - t0), t0)
        for tc in plan.crashes:
            put(mix, self._crash_clip(), tc)
            put(mix, self._kick() * 0.9, tc)
        for ts in plan.stingers:
            put(mix, self._stinger_clip(), ts)
        for tw in plan.whooshes:
            put(mix, self._whoosh_clip(), tw - 0.30)

        # light stereo: arp/hat slightly wider via a 9 ms Haas offset on the right channel
        d = int(0.009 * SR)
        right = np.concatenate([np.zeros(d), mix[:-d]]) * 0.35 + mix * 0.65
        return np.stack([mix, right], axis=1)

    def _duck_curve(self, events: list[AudioEvent], n: int) -> np.ndarray:
        g = np.ones(n)
        rel = int(0.22 * SR)
        shape = 1.0 - 0.45 * np.exp(-np.arange(rel) / SR / 0.07)
        for ev in events:
            if ev.kind in ("SHUTTLECOCK_CONTACT", "SMASH"):
                a = int(ev.t * SR)
                if 0 <= a < n:
                    b = min(n, a + rel)
                    g[a:b] = np.minimum(g[a:b], shape[: b - a])
        return g

    # ── crowd bed ───────────────────────────────────────────────────────────
    def _build_crowd_bed(self, plan: MusicPlan, total: float) -> np.ndarray:
        n = int(total * SR)
        t = np.arange(n) / SR
        out = np.zeros((n, 2))
        swell = np.ones(n)
        for ts in plan.crowd_swells:
            swell += 1.2 * np.exp(-((t - ts) / 0.9) ** 2)
        for ch in (0, 1):
            babble = np.zeros(n)
            for lo, hi, rate in ((280.0, 620.0, 0.37), (650.0, 1300.0, 0.53), (1400.0, 2600.0, 0.71)):
                band = _bp(self.mrng.standard_normal(n), lo, hi)
                mod = 0.7 + 0.3 * np.sin(2 * np.pi * rate * t + self.mrng.uniform(0, 6.28))
                babble += band * mod
            out[:, ch] = _norm_rms(babble, -34.0) * swell
        return out

    # ── render ──────────────────────────────────────────────────────────────
    def render_v5(self, events: list[AudioEvent], total_duration: float, out_wav: str, plan: MusicPlan,
                  music_db: float = -22.0, hit_gain: float = 1.35) -> dict:
        n_total = int(SR * total_duration)
        bus_ambient = self._build_ambient_layer(total_duration) + self._build_crowd_bed(plan, total_duration)
        bus_action = np.zeros((n_total, 2))
        bus_foley = np.zeros((n_total, 2))
        bus_crowd = np.zeros((n_total, 2))

        for ev in events:
            if ev.kind == "SHUTTLECOCK_CONTACT":
                self._place_mono(bus_action, self._synth_action(ev.shot_type), ev.t, ev.pan)
            elif ev.kind == "SMASH":
                self._place_mono(bus_action, self._synth_action("smash"), ev.t, ev.pan)
            elif ev.kind == "SHUTTLECOCK_LANDING":
                self._place_mono(bus_action, self._synth_action("landing"), ev.t, ev.pan)
            elif ev.kind in ("PLAYER_JUMP", "PLAYER_LAND"):
                self._place_mono(bus_foley, self._synth_foley(ev.kind), ev.t, ev.pan)
            elif ev.kind == "CROWD_OOH":
                self._place_stereo(bus_crowd, self._synth_short_ooh() * 1.4, ev.t)
            elif ev.kind == "RALLY_END":
                if self._real_applause is not None:
                    self._place_stereo(bus_crowd, self._real_applause * 1.3, ev.t)

        music = self._build_music(plan, total_duration)
        active = np.abs(music).max(axis=1) > 1e-6
        if active.any():
            rms = float(np.sqrt(np.mean(music[active] ** 2))) + 1e-9
            music *= (10.0 ** (music_db / 20.0)) / rms
        music *= self._duck_curve(events, n_total)[:, None]

        master = (bus_ambient + _subtle_room_reverb((bus_action + bus_foley) * hit_gain, wet=0.05)
                  + bus_crowd + music)

        ceiling = 10.0 ** (-1.8 / 20.0)
        peak = float(np.max(np.abs(master))) + 1e-9
        if peak > ceiling:
            master *= ceiling / peak

        pcm = (np.clip(master, -1.0, 1.0) * 32767.0).astype(np.int16)
        os.makedirs(os.path.dirname(out_wav), exist_ok=True)
        with wave.open(out_wav, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        return {"duration_s": round(total_duration, 2), "events": len(events)}


def map_sim_events_to_hook(ctrl, segments) -> list[AudioEvent]:
    """Re-time a rally controller's audio events into a Hook scene that animates t_sim directly.

    segments: [(real_start, real_end, sim_start, sim_end, rate_func), ...] in Hook order.
    Events whose sim time falls in a segment are placed by numerically inverting its rate_func.
    """
    tw = ctrl.time_warp
    out: list[AudioEvent] = []
    for ev in ctrl.extract_stylized_audio_events(scene_real_offset=0.0):
        if ev.kind == "RALLY_END":
            continue
        s = tw.real_to_sim(ev.t)
        for r0, r1, s0, s1, rf in segments:
            if s0 <= s < s1 and s1 > s0:
                target = (s - s0) / (s1 - s0)
                lo, hi = 0.0, 1.0
                for _ in range(40):
                    mid = 0.5 * (lo + hi)
                    if rf(mid) < target:
                        lo = mid
                    else:
                        hi = mid
                out.append(AudioEvent(r0 + 0.5 * (lo + hi) * (r1 - r0), ev.kind, ev.pan, ev.shot_type))
                break
    return sorted(out, key=lambda e: e.t)

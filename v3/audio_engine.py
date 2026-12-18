"""
v3/audio_engine.py — Stylized Realistic Audio Engine (4 Clean Layers).

Designed specifically for Stickman Badminton V3 animation (per prompt-sound.md):
  Sound synchronization > Naturalness > Immersion > Cinematic Effects.

  Layer 1 — Ambient Background : Ultra-clean, steady indoor gym air (-34 dB).
                                  NO raw match audio bed (zero mismatched hits!).
  Layer 2 — Main Action Sound  : Crisp, dry, frame-accurate badminton impacts
                                  (clear, drop, drive, defense_block, dive_save,
                                   smash, shuttlecock_landing) with natural variation.
  Layer 3 — Movement Foley     : Purposeful ONLY on big visible jumps & landings
                                  (zero footstep spam on normal rally shots).
  Layer 4 — Crowd & Emotion    : Selective short 'ooh' after climax smash/dive save
                                  and clean applause ONLY on RALLY_END / POINT_WON.
"""

from dataclasses import dataclass
import os
import subprocess
import wave
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100


@dataclass
class AudioEvent:
    t: float
    kind: str         # SHUTTLECOCK_CONTACT, SMASH, SHUTTLECOCK_LANDING,
                      # PLAYER_JUMP, PLAYER_LAND, CROWD_OOH, RALLY_END
    pan: float = 0.0
    shot_type: str = "clear"  # clear | drop | drive | defense_block | dive_save | smash


def _bp(sig: np.ndarray, low: float, high: float, order: int = 3) -> np.ndarray:
    nyq = 0.5 * SR
    b, a = butter(order, [max(20.0, low) / nyq, min(nyq - 100.0, high) / nyq], btype="band")
    return lfilter(b, a, sig)


def _hp(sig: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    b, a = butter(order, cutoff / (0.5 * SR), btype="high")
    return lfilter(b, a, sig)


def _lp(sig: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    b, a = butter(order, cutoff / (0.5 * SR), btype="low")
    return lfilter(b, a, sig)


def _norm_rms(sig: np.ndarray, target_db: float) -> np.ndarray:
    rms = float(np.sqrt(np.mean(sig ** 2))) + 1e-9
    return sig * ((10.0 ** (target_db / 20.0)) / rms)


def _subtle_room_reverb(stereo: np.ndarray, wet: float = 0.05) -> np.ndarray:
    """Very light indoor room air (5% wet) — keeps hits crisp and never muddy."""
    rev = np.zeros_like(stereo)
    for idx, (d_ms, g) in enumerate([(23.0, 0.35), (34.0, 0.25)]):
        d = int(d_ms * SR / 1000.0) + (idx % 2) * 13
        rev[d:] += stereo[:-d] * g
    rev[:, 0] = _lp(rev[:, 0], 3500.0, order=2)
    rev[:, 1] = _lp(rev[:, 1], 3500.0, order=2)
    return stereo + rev * wet


class StylizedBadmintonAudio:
    """4-Layer Stylized Realistic Audio Mixer."""

    def __init__(self, applause_source_video: str | None = None):
        self.rng = np.random.default_rng(3030)
        self._real_applause = self._load_clean_applause(applause_source_video)

    def _load_clean_applause(self, video_path: str | None) -> np.ndarray | None:
        """Load ONLY the clean post-point applause tail (64.4s - 69.4s), zero match hits."""
        if not video_path or not os.path.exists(video_path):
            return None
        wav_path = "output/test2/_src_audio.wav"
        if not os.path.exists(wav_path):
            os.makedirs(os.path.dirname(wav_path), exist_ok=True)
            subprocess.run(
                ["ffmpeg", "-y", "-i", video_path, "-vn", "-acodec", "pcm_s16le", "-ar", str(SR), "-ac", "2", wav_path, "-loglevel", "error"],
                check=True,
            )
        with wave.open(wav_path, "rb") as wf:
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64)
            src = raw.reshape(-1, 2) / 32768.0
        s0, s1 = int(64.4 * SR), int(69.4 * SR)
        if s1 > len(src):
            return None
        seg = src[s0:s1].copy()
        seg[:, 0] = _hp(seg[:, 0], 180.0, order=2)
        seg[:, 1] = _hp(seg[:, 1], 180.0, order=2)
        dur = len(seg) / SR
        t = np.linspace(0.0, dur, len(seg), endpoint=False)
        env = np.clip(t / 0.30, 0.0, 1.0) * np.clip((dur - t) / 1.6, 0.0, 1.0)
        seg *= env[:, None]
        rms = float(np.sqrt(np.mean(seg ** 2))) + 1e-9
        return seg * ((10.0 ** (-20.0 / 20.0)) / rms)

    # ── LAYER 1: AMBIENT BACKGROUND (Very quiet, clean, steady indoor gym) ──
    def _build_ambient_layer(self, total_duration: float) -> np.ndarray:
        n = int(SR * total_duration)
        t = np.linspace(0.0, total_duration, n, endpoint=False)
        # Soft, steady, warm indoor room tone (zero random pops or mismatched hits)
        raw_l = self.rng.standard_normal(n)
        raw_r = self.rng.standard_normal(n)
        air_l = _norm_rms(_bp(raw_l, 150.0, 720.0, order=2), -34.0)
        air_r = _norm_rms(_bp(raw_r, 150.0, 720.0, order=2), -34.0)
        env = np.clip(t / 1.5, 0.0, 1.0) * np.clip((total_duration - t) / 2.0, 0.0, 1.0)
        return np.stack([air_l * env, air_r * env], axis=1)

    # ── LAYER 2: MAIN ACTION SOUND (Crisp, natural, distinct per shot type) ─
    def _synth_action(self, shot_type: str) -> np.ndarray:
        pvar = float(self.rng.uniform(0.96, 1.04))
        gvar = 10.0 ** (float(self.rng.uniform(-1.0, 1.0)) / 20.0)

        if shot_type == "drop":
            dur = 0.055
            n = int(SR * dur)
            t = np.linspace(0.0, dur, n, endpoint=False)
            ping = np.sin(2 * np.pi * (540.0 * pvar) * t * np.exp(-2.5 * t)) * np.exp(-68.0 * t)
            click = _bp(self.rng.standard_normal(n), 1400.0, 3800.0, order=2) * np.exp(-110.0 * t)
            sig = 0.55 * ping + 0.40 * click
            return sig * 0.34 * gvar

        if shot_type == "clear":
            dur = 0.075
            n = int(SR * dur)
            t = np.linspace(0.0, dur, n, endpoint=False)
            ping = np.sin(2 * np.pi * (680.0 * pvar) * t * np.exp(-3.0 * t)) * np.exp(-52.0 * t)
            overtone = np.sin(2 * np.pi * (1420.0 * pvar) * t) * np.exp(-75.0 * t) * 0.25
            click = _bp(self.rng.standard_normal(n), 1800.0, 5400.0, order=2) * np.exp(-88.0 * t)
            sig = 0.55 * ping + overtone + 0.50 * click
            return sig * 0.54 * gvar

        if shot_type == "drive":
            dur = 0.070
            n = int(SR * dur)
            t = np.linspace(0.0, dur, n, endpoint=False)
            ping = np.sin(2 * np.pi * (760.0 * pvar) * t * np.exp(-3.2 * t)) * np.exp(-56.0 * t)
            click = _bp(self.rng.standard_normal(n), 2100.0, 6200.0, order=2) * np.exp(-92.0 * t)
            sig = 0.52 * ping + 0.58 * click
            return sig * 0.60 * gvar

        if shot_type in ("defense_block", "dive_save"):
            dur = 0.065
            n = int(SR * dur)
            t = np.linspace(0.0, dur, n, endpoint=False)
            ping = np.sin(2 * np.pi * (820.0 * pvar) * t * np.exp(-3.5 * t)) * np.exp(-62.0 * t)
            click = _bp(self.rng.standard_normal(n), 2200.0, 6400.0, order=2) * np.exp(-95.0 * t)
            sig = 0.50 * ping + 0.55 * click
            return sig * 0.56 * gvar

        if shot_type == "smash":
            # Sharp, natural acoustic smash crack (tight punch, NO cartoon sub-bass!)
            dur = 0.125
            n = int(SR * dur)
            t = np.linspace(0.0, dur, n, endpoint=False)
            string_snap = np.sin(2 * np.pi * (910.0 * pvar) * t * np.exp(-4.0 * t)) * np.exp(-38.0 * t)
            body_pop = np.sin(2 * np.pi * (210.0 * np.exp(-10.0 * t) + 115.0) * t) * np.exp(-34.0 * t)
            crack = _bp(self.rng.standard_normal(n), 2000.0, 7400.0, order=2) * np.exp(-68.0 * t)
            sig = 0.55 * string_snap + 0.42 * body_pop + 0.80 * crack
            return np.tanh(sig * 1.25) * 0.78 * gvar

        # shuttlecock_landing: light cork tap on PVC court mat
        dur = 0.045
        n = int(SR * dur)
        t = np.linspace(0.0, dur, n, endpoint=False)
        tap = np.sin(2 * np.pi * (380.0 * pvar) * t) * np.exp(-95.0 * t)
        mat = _bp(self.rng.standard_normal(n), 600.0, 2200.0, order=2) * np.exp(-120.0 * t)
        return (0.45 * tap + 0.35 * mat) * 0.32

    # ── LAYER 3: MOVEMENT FOLEY (Minimal, crisp, only on big visible moves) ─
    def _synth_foley(self, kind: str) -> np.ndarray:
        if kind == "PLAYER_JUMP":
            dur = 0.095
            n = int(SR * dur)
            t = np.linspace(0.0, dur, n, endpoint=False)
            f0 = float(self.rng.uniform(2200.0, 2650.0))
            squeak = np.sin(2 * np.pi * (f0 + 380.0 * t / dur) * t) * np.sin(np.pi * t / dur) * np.exp(-22.0 * t)
            push = _bp(self.rng.standard_normal(n), 150.0, 520.0, order=2) * np.exp(-58.0 * t)
            return _norm_rms(push, -26.0) + _norm_rms(squeak, -31.0)
        # PLAYER_LAND
        dur = 0.105
        n = int(SR * dur)
        t = np.linspace(0.0, dur, n, endpoint=False)
        thud = _bp(self.rng.standard_normal(n), 95.0, 340.0, order=2) * np.exp(-44.0 * t)
        return _norm_rms(thud, -24.5)

    # ── LAYER 4: CROWD & EMOTION (Short subtle 'ooh' + clean ending applause)
    def _synth_short_ooh(self) -> np.ndarray:
        dur = 1.15
        n = int(SR * dur)
        t = np.linspace(0.0, dur, n, endpoint=False)
        env = np.clip(t / 0.14, 0.0, 1.0) * np.exp(-2.4 * np.maximum(0.0, t - 0.18))
        out = np.zeros((n, 2))
        for ch in (0, 1):
            noise = self.rng.standard_normal(n)
            f1 = _norm_rms(_bp(noise, 360.0, 500.0, order=3), -23.5)
            f2 = _norm_rms(_bp(noise, 760.0, 980.0, order=3), -26.5)
            out[:, ch] = (f1 + f2) * env
        return out

    def _place_mono(self, buf: np.ndarray, clip: np.ndarray, ts: float, pan: float):
        start = int(ts * SR)
        if start < 0 or start >= len(buf):
            return
        end = min(len(buf), start + len(clip))
        seg = clip[: end - start]
        pan_c = max(-0.55, min(0.55, pan))
        buf[start:end, 0] += seg * float(np.cos((pan_c + 1.0) * np.pi / 4.0))
        buf[start:end, 1] += seg * float(np.sin((pan_c + 1.0) * np.pi / 4.0))

    def _place_stereo(self, buf: np.ndarray, clip: np.ndarray, ts: float):
        start = int(ts * SR)
        if start < 0 or start >= len(buf):
            return
        end = min(len(buf), start + len(clip))
        buf[start:end] += clip[: end - start]

    def render(self, events: list[AudioEvent], total_duration: float, out_wav: str) -> dict:
        n_total = int(SR * total_duration)
        bus_ambient = self._build_ambient_layer(total_duration)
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
                self._place_stereo(bus_crowd, self._synth_short_ooh(), ev.t)
            elif ev.kind == "RALLY_END":
                if self._real_applause is not None:
                    self._place_stereo(bus_crowd, self._real_applause, ev.t)

        # Very subtle indoor room air (5% wet) on action + foley only
        master = bus_ambient + _subtle_room_reverb(bus_action + bus_foley, wet=0.05) + bus_crowd

        # Soft safety ceiling (-1.5 dBFS in WAV so AAC True Peak stays strictly <= -1.0 dBTP!)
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

        return {
            "duration_s": round(total_duration, 2),
            "events_count": len(events),
            "wav_rms_db": round(20.0 * np.log10(float(np.sqrt(np.mean(master ** 2))) + 1e-9), 2),
            "wav_peak_db": round(20.0 * np.log10(float(np.max(np.abs(master))) + 1e-9), 2),
        }


def extract_stylized_events(ctrl, scene_real_offset: float = 2.0) -> list[AudioEvent]:
    """
    Clean Event-Driven Dispatcher (per prompt-sound.md):
    - Every shuttlecock contact fires its exact shot_type sound on the EXACT contact frame.
    - Movement foley ONLY fires on major visible Jumps & Landings (zero footstep spam).
    - Crowd 'ooh' ONLY fires after the climax smash & dive save (natural 170ms delay).
    - Applause ONLY fires on RALLY_END after shuttlecock touches down IN.
    """
    tw = ctrl.time_warp
    events: list[AudioEvent] = []
    smash_count = 0

    for s in ctrl.shots:
        tc_real = scene_real_offset + tw.sim_to_real(s.t_contact)
        pan = max(-0.55, min(0.55, s.hitter_pos[0] / 3.5))

        if s.shot_type == "smash":
            smash_count += 1
            events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact - 0.78), "PLAYER_JUMP", pan))
            events.append(AudioEvent(tc_real, "SMASH", pan, shot_type="smash"))
            events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact + 1.05), "PLAYER_LAND", pan))
            # Short subtle 'ooh' only on the climax smashes (not every single hit)
            if smash_count >= 2 and s.t_floor_land is None:
                events.append(AudioEvent(tc_real + 0.17, "CROWD_OOH", 0.0))

        elif s.shot_type == "dive_save":
            events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact - 1.15), "PLAYER_JUMP", pan))
            events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type="dive_save"))
            events.append(AudioEvent(tc_real + 0.17, "CROWD_OOH", 0.0))
            events.append(AudioEvent(scene_real_offset + tw.sim_to_real(s.t_contact + 0.78), "PLAYER_LAND", pan))

        elif s.shot_type == "clear":
            events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type="clear"))

        elif s.shot_type == "defense_block":
            events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type="defense_block"))

        else:
            st = "drop" if s.apex_boost <= 1.35 else "drive"
            events.append(AudioEvent(tc_real, "SHUTTLECOCK_CONTACT", pan, shot_type=st))

        # Winning point floor touchdown + bounce + clean applause on RALLY_END
        if s.t_floor_land is not None and s.floor_pos is not None:
            t_land = scene_real_offset + tw.sim_to_real(s.t_floor_land)
            f_pan = max(-0.55, min(0.55, s.floor_pos[0] / 3.5))
            events.append(AudioEvent(t_land, "SHUTTLECOCK_LANDING", f_pan))
            events.append(AudioEvent(t_land + 0.42, "SHUTTLECOCK_LANDING", f_pan))
            events.append(AudioEvent(t_land + 0.22, "RALLY_END", 0.0))

    return sorted(events, key=lambda e: e.t)

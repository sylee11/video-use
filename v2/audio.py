"""
v2/audio.py — Procedural Sports Audio Engine for Stickman Badminton V2.0.

Synthesizes clean, deterministic sound effects & subtle rhythmic background bed
using numpy + scipy (100% self-contained, no unverified external audio files):
- badminton_hit: tight string pop + crisp high-frequency transient
- smash_impact: heavy low-mid punch + whip crack + bright string snap
- footstep: subtle court sneaker tap / plant-foot grip squeak
- slowmo_whoosh: gentle low-pass pitch drop for brief slow-mo contact highlight
- bg_music: minimalist low-volume athletic pulse keeping 38s pacing tight
- victory_sound: clean harmonic chord chime + gentle applause swell
"""

import wave
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100


def _bandpass(sig: np.ndarray, low: float, high: float, order: int = 3) -> np.ndarray:
    nyq = 0.5 * SR
    b, a = butter(order, [max(10.0, low) / nyq, min(nyq - 100.0, high) / nyq], btype="band")
    return lfilter(b, a, sig)


def _norm_rms(sig: np.ndarray, target_db: float) -> np.ndarray:
    """Normalize signal to an exact target RMS in dBFS so bandpass never crushes loudness."""
    rms = float(np.sqrt(np.mean(sig ** 2))) + 1e-9
    target_rms = 10.0 ** (target_db / 20.0)
    return sig * (target_rms / rms)


def synth_badminton_hit(rng: np.random.Generator, pitch_var: float = 1.0) -> np.ndarray:
    dur = 0.11
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Crisp string bed ping (~680 Hz decaying quickly) + tight filtered noise transient
    f0 = 680.0 * pitch_var
    tone = np.sin(2 * np.pi * f0 * t * np.exp(-3.5 * t)) * np.exp(-42.0 * t)
    noise = _bandpass(rng.standard_normal(n), 1400.0, 5200.0) * np.exp(-65.0 * t)
    sig = 0.55 * tone + 0.50 * noise
    return sig * 0.72


def synth_smash_impact(rng: np.random.Generator) -> np.ndarray:
    dur = 0.24
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Sub punch + whip crack + bright string resonance
    sub = np.sin(2 * np.pi * (165.0 * np.exp(-8.0 * t) + 65.0) * t) * np.exp(-18.0 * t)
    ping = np.sin(2 * np.pi * 880.0 * t) * np.exp(-32.0 * t)
    crack = _bandpass(rng.standard_normal(n), 1800.0, 7500.0) * np.exp(-48.0 * t)
    sig = 0.75 * sub + 0.45 * ping + 0.85 * crack
    return np.tanh(sig * 1.4) * 0.92


def synth_footstep(rng: np.random.Generator, squeak: bool = False) -> np.ndarray:
    dur = 0.085
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    thud = _bandpass(rng.standard_normal(n), 120.0, 480.0) * np.exp(-55.0 * t)
    sig = thud * 0.40
    if squeak:
        # Subtle court shoe grip chirp for plant foot / dive launch
        sq = np.sin(2 * np.pi * (2400.0 + 600.0 * t / dur) * t) * np.sin(np.pi * t / dur) * np.exp(-16.0 * t)
        sig += sq * 0.14
    return sig


def synth_slowmo_whoosh(rng: np.random.Generator, dur: float = 0.48) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.6
    # Smooth downward bass swell
    freq = 150.0 * np.exp(-1.8 * t / dur) + 52.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * env * 0.34
    air = _bandpass(rng.standard_normal(n), 220.0, 900.0) * env * 0.18
    return sub + air


def synth_victory_sound(rng: np.random.Generator) -> np.ndarray:
    dur = 3.2
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Clean bright C-major9 arpeggiated chime
    chime = np.zeros(n)
    notes = [(0.00, 523.25), (0.10, 659.25), (0.20, 783.99), (0.32, 1046.50)]
    for onset, freq in notes:
        mask = t >= onset
        dt = t[mask] - onset
        chime[mask] += np.sin(2 * np.pi * freq * dt) * np.exp(-2.8 * dt) * 0.18
        chime[mask] += np.sin(2 * np.pi * freq * 2.0 * dt) * np.exp(-5.0 * dt) * 0.05
    return chime


def synth_arena_ambience(rng: np.random.Generator, total_duration: float) -> tuple[np.ndarray, np.ndarray]:
    """
    Continuous stereo stadium hall atmosphere:
    - Low arena air/reverb floor (110-260 Hz)
    - Warm distant crowd murmur (320-1050 Hz) with slow organic breathing modulation
    - Decorrelated L/R channels for wide stadium immersion
    """
    n = int(SR * total_duration)
    t = np.linspace(0.0, total_duration, n, endpoint=False)
    # Slow organic swell so the arena feels alive
    mod_l = 0.82 + 0.18 * np.sin(2 * np.pi * 0.17 * t + 0.3)
    mod_r = 0.82 + 0.18 * np.sin(2 * np.pi * 0.19 * t + 1.9)

    raw_l = rng.standard_normal(n)
    raw_r = rng.standard_normal(n)

    hall_l = _norm_rms(_bandpass(raw_l, 110.0, 280.0, order=2), -26.0)
    hall_r = _norm_rms(_bandpass(raw_r, 110.0, 280.0, order=2), -26.0)

    murmur_l = _norm_rms(_bandpass(raw_l, 320.0, 1200.0, order=2), -23.5) * mod_l
    murmur_r = _norm_rms(_bandpass(raw_r, 320.0, 1200.0, order=2), -23.5) * mod_r

    fade_in = np.clip(t / 1.5, 0.0, 1.0)
    fade_out = np.clip((total_duration - t) / 2.2, 0.0, 1.0)
    env = fade_in * fade_out
    return (hall_l + murmur_l) * env, (hall_r + murmur_r) * env


def _synth_textured_claps(rng: np.random.Generator, dur: float, density: float = 95.0) -> np.ndarray:
    """Stochastic multi-hand applause texture (distinct micro-clap impulses, not flat static)."""
    n = int(SR * dur)
    out = np.zeros(n)
    n_claps = int(dur * density)
    clap_len = int(0.022 * SR)
    t_c = np.linspace(0.0, 0.022, clap_len, endpoint=False)
    clap_env = np.exp(-150.0 * t_c)

    for _ in range(n_claps):
        idx = int(rng.integers(0, max(1, n - clap_len)))
        amp = float(rng.uniform(0.35, 1.0))
        burst = _bandpass(rng.standard_normal(clap_len), float(rng.uniform(900, 1500)), float(rng.uniform(2800, 4600)), order=2)
        out[idx:idx + clap_len] += burst * clap_env * amp
    return _norm_rms(out, -16.0)


def synth_crowd_ooh(rng: np.random.Generator, intensity: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """
    Crowd 'Oooooh!' awe/gasp reaction on big smashes & dive saves.
    RMS-normalized vocal-formant filters (F1 ~420 Hz, F2 ~860 Hz) clearly audible over court SFX.
    """
    dur = 1.45 if intensity <= 1.0 else 1.95
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = np.clip(t / 0.14, 0.0, 1.0) * np.exp(-1.9 * np.maximum(0.0, t - 0.22))

    out_l = np.zeros(n)
    out_r = np.zeros(n)
    target_db = -14.0 if intensity <= 1.0 else -12.0
    for ch, out in ((0, out_l), (1, out_r)):
        noise = rng.standard_normal(n)
        f1 = _norm_rms(_bandpass(noise, 340.0, 500.0, order=3), target_db)
        f2 = _norm_rms(_bandpass(noise, 740.0, 1020.0, order=3), target_db - 2.5)
        air = _norm_rms(_bandpass(noise, 1400.0, 2600.0, order=2), target_db - 8.0)
        # Warm chorus vocal swell
        f_base = 230.0 + 42.0 * np.exp(-3.5 * t) + ch * 5.0
        hum = _norm_rms(np.sin(2 * np.pi * np.cumsum(f_base) / SR), target_db - 9.0)
        out[:] = (f1 + f2 + air + hum) * env

    if intensity > 1.05:
        cl_l = _synth_textured_claps(rng, dur, density=95.0) * env * 0.85
        cl_r = _synth_textured_claps(rng, dur, density=95.0) * env * 0.85
        out_l += cl_l
        out_r += cl_r
    return out_l, out_r


def synth_crowd_roar(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Big stadium roar + energetic applause swell when a marathon rally point is won!"""
    dur = 4.5
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env_roar = np.clip(t / 0.22, 0.0, 1.0) * np.exp(-0.68 * np.maximum(0.0, t - 0.65))
    env_clap = np.clip(t / 0.35, 0.0, 1.0) * np.exp(-0.50 * np.maximum(0.0, t - 1.10))

    out_l = np.zeros(n)
    out_r = np.zeros(n)
    for out in (out_l, out_r):
        noise = rng.standard_normal(n)
        roar = (
            _norm_rms(_bandpass(noise, 380.0, 680.0, order=3), -13.0)
            + _norm_rms(_bandpass(noise, 950.0, 1650.0, order=3), -14.5)
            + _norm_rms(_bandpass(noise, 1800.0, 3400.0, order=2), -18.5)
        ) * env_roar
        claps = _synth_textured_claps(rng, dur, density=145.0) * env_clap * 1.15
        out[:] = roar + claps
    return out_l, out_r


def synth_bg_music(total_duration: float) -> np.ndarray:
    """Minimalist athletic pulse bed (subtle -22 dB) that complements stadium ambience."""
    n = int(SR * total_duration)
    t = np.linspace(0.0, total_duration, n, endpoint=False)
    bpm = 124.0
    beat_sec = 60.0 / bpm
    beat_phase = (t % beat_sec) / beat_sec

    pulse = np.sin(2 * np.pi * 65.0 * (beat_phase * beat_sec)) * np.exp(-14.0 * beat_phase) * 0.065
    pad = (
        np.sin(2 * np.pi * 130.81 * t) * 0.024
        + np.sin(2 * np.pi * 196.00 * t) * 0.018
        + np.sin(2 * np.pi * 246.94 * t) * 0.012
    )
    fade_in = np.clip(t / 1.2, 0.0, 1.0)
    fade_out = np.clip((total_duration - t) / 2.0, 0.0, 1.0)
    return (pulse + pad) * fade_in * fade_out


def render_audio_track(events: list[tuple[float, str, float]], total_duration: float, out_wav: str):
    """
    Render stereo WAV file with stadium arena ambience + crowd reactions + synced badminton SFX.
    Event tuple: (timestamp_sec, kind, pan in [-1, 1]).
    """
    rng = np.random.default_rng(42)
    n_total = int(SR * total_duration)
    music = synth_bg_music(total_duration)
    amb_l, amb_r = synth_arena_ambience(rng, total_duration)
    left = music + amb_l
    right = music + amb_r

    for ts, kind, pan in events:
        start = int(ts * SR)
        if start < 0 or start >= n_total:
            continue

        # Stereo crowd reaction events
        if kind in ("crowd_ooh", "crowd_wow", "crowd_roar"):
            if kind == "crowd_ooh":
                cl, cr = synth_crowd_ooh(rng, intensity=1.0)
            elif kind == "crowd_wow":
                cl, cr = synth_crowd_ooh(rng, intensity=1.35)
            else:
                cl, cr = synth_crowd_roar(rng)
            end = min(n_total, start + len(cl))
            left[start:end] += cl[: end - start]
            right[start:end] += cr[: end - start]
            continue

        # Mono directional court SFX
        if kind == "hit":
            clip = synth_badminton_hit(rng, pitch_var=float(rng.uniform(0.94, 1.08)))
        elif kind == "smash":
            clip = synth_smash_impact(rng)
        elif kind == "footstep":
            clip = synth_footstep(rng, squeak=False)
        elif kind == "squeak":
            clip = synth_footstep(rng, squeak=True)
        elif kind == "whoosh":
            clip = synth_slowmo_whoosh(rng)
        elif kind == "victory":
            clip = synth_victory_sound(rng)
        else:
            continue

        end = min(n_total, start + len(clip))
        seg = clip[: end - start]

        pan_c = max(-0.7, min(0.7, pan))
        gain_l = np.cos((pan_c + 1.0) * np.pi / 4.0)
        gain_r = np.sin((pan_c + 1.0) * np.pi / 4.0)
        left[start:end] += seg * gain_l
        right[start:end] += seg * gain_r

    # Soft limiter & 16-bit PCM stereo export
    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-6
    if peak > 0.92:
        stereo = stereo * (0.92 / peak)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

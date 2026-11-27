#!/usr/bin/env python3
"""
Frame-Synced Procedural Cinema Foley & Acoustic Motif Synthesizer
for 'The Last Light (마지막 볕)' — 88.000s, 24 fps (2112 frames), 48 kHz Stereo.

Implements every exact frame cue in §9.1, §9.2, and §9.3 of source_prompt_pack.md:
- Frame-to-time formula: t(f) = (f - 1) / 24.0
- Steady 6 m/s west wind bed (ducked/muffled during S06 smoke, fading to silence in S11,
  hard-cut at f1921, cold twilight return in S16, final beat silence f2101-2112)
- Exact 0.8 Hz Lantern Breath peaks on all §9.2 frames
- Exact 0.3s Ward Arc glass hums on all 12 §9.2 frames (omitting f1511 before f1512)
- Sun Tone (glass harmonics + high string harmonics) & Dawnedge charge cues
- Every shot-level dramatic Foley beat S01..S16 including:
  * f1512 (62.958s): 0.500s total silence -> single dry glass TICK
  * f1817 (75.667s): brightest pure white-gold crystalline bell chord in the film
  * f1921 (80.000s): single-frame colossal impact -> INSTANT TOTAL SILENCE -> subtle tinnitus
  * f2041/f2065/f2101: 3x golden crack flare -> thrashing flame & choir discord -> final silence
"""
import math
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 48000
DUR = 88.000
N = int(round(SR * DUR))  # 4,224,000 samples exact
OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "foley.wav")

rng = np.random.default_rng(20261127)


def f2t(frame: float) -> float:
    """Exact prompt-pack formula: frame f starts at (f - 1) / 24 seconds."""
    return (frame - 1.0) / 24.0


def t2s(sec: float) -> int:
    return int(round(sec * SR))


def pink_noise(n: int) -> np.ndarray:
    """High-quality FFT 1/f pink noise."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    scale = np.ones_like(freqs)
    scale[1:] = 1.0 / np.sqrt(freqs[1:])
    scale[0] = 0.0
    out = np.fft.irfft(spec * scale, n=n)
    peak = np.max(np.abs(out)) + 1e-12
    return out / peak


def brown_noise(n: int) -> np.ndarray:
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    scale = np.zeros_like(freqs)
    scale[1:] = 1.0 / np.maximum(freqs[1:], 12.0)
    out = np.fft.irfft(spec * scale, n=n)
    peak = np.max(np.abs(out)) + 1e-12
    return out / peak


def bp_filter(x: np.ndarray, lo: float, hi: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    lo_c = max(lo / nyq, 1e-4)
    hi_c = min(hi / nyq, 0.99)
    sos = butter(order, [lo_c, hi_c], btype="bandpass", output="sos")
    return sosfilt(sos, x)


def lp_filter(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    sos = butter(order, min(cutoff / (SR * 0.5), 0.99), btype="lowpass", output="sos")
    return sosfilt(sos, x)


def hp_filter(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    sos = butter(order, max(cutoff / (SR * 0.5), 1e-4), btype="highpass", output="sos")
    return sosfilt(sos, x)


def pan_gains(pan: float) -> tuple[float, float]:
    """Constant-power stereo panning (-1.0 left .. +1.0 right)."""
    p = max(-1.0, min(1.0, pan))
    ang = (p + 1.0) * (math.pi / 4.0)
    return math.cos(ang), math.sin(ang)


def add_mono(buf: np.ndarray, start_s: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.0):
    i0 = t2s(start_s)
    if i0 >= N or i0 + len(sig) <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    length = min(len(sig) - s0, N - d0)
    if length <= 0:
        return
    gl, gr = pan_gains(pan)
    seg = sig[s0 : s0 + length] * gain
    buf[d0 : d0 + length, 0] += seg * gl
    buf[d0 : d0 + length, 1] += seg * gr


def add_stereo(buf: np.ndarray, start_s: float, sig: np.ndarray, gain: float = 1.0):
    i0 = t2s(start_s)
    if i0 >= N or i0 + sig.shape[0] <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    length = min(sig.shape[0] - s0, N - d0)
    if length <= 0:
        return
    buf[d0 : d0 + length] += sig[s0 : s0 + length] * gain


def add_panning_mono(buf: np.ndarray, start_s: float, sig: np.ndarray, gain: float, pan0: float, pan1: float):
    i0 = t2s(start_s)
    if i0 >= N or i0 + len(sig) <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    length = min(len(sig) - s0, N - d0)
    if length <= 0:
        return
    pans = np.linspace(pan0, pan1, len(sig))[s0 : s0 + length]
    angs = (np.clip(pans, -1.0, 1.0) + 1.0) * (math.pi / 4.0)
    seg = sig[s0 : s0 + length] * gain
    buf[d0 : d0 + length, 0] += seg * np.cos(angs)
    buf[d0 : d0 + length, 1] += seg * np.sin(angs)


def synth_sine_sweep(dur: float, f0: float, f1: float, exp_sweep: bool = True) -> np.ndarray:
    n = max(1, t2s(dur))
    t = np.linspace(0.0, dur, n, endpoint=False)
    if exp_sweep and abs(f1 - f0) > 1e-3 and f0 > 0 and f1 > 0:
        k = (f1 / f0) ** (1.0 / max(dur, 1e-6))
        phase = 2.0 * math.pi * f0 * (k**t - 1.0) / math.log(k)
    else:
        phase = 2.0 * math.pi * (f0 * t + 0.5 * (f1 - f0) * t * t / max(dur, 1e-6))
    return np.sin(phase)


def env_ad(n: int, atk_s: float, rel_s: float) -> np.ndarray:
    e = np.ones(n, dtype=np.float64)
    na = min(n, max(1, t2s(atk_s)))
    nr = min(n, max(1, t2s(rel_s)))
    e[:na] *= 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, na)))
    e[-nr:] *= 0.5 * (1.0 + np.cos(np.linspace(0, math.pi, nr)))
    return e


def build_wind_bed() -> np.ndarray:
    """Steady 6 m/s west wind bed sculpted across all 16 shots."""
    t = np.arange(N, dtype=np.float64) / SR
    pL = pink_noise(N)
    pR = pink_noise(N)
    bL = brown_noise(N)
    bR = brown_noise(N)

    # Low desert rumble + mid howl + salt air shimmer
    lowL = bp_filter(bL, 45, 220, 3)
    lowR = bp_filter(bR, 48, 235, 3)
    midL = bp_filter(pL, 280, 780, 3) * (0.65 + 0.35 * np.sin(2 * math.pi * 0.17 * t + 0.4))
    midR = bp_filter(pR, 300, 820, 3) * (0.65 + 0.35 * np.sin(2 * math.pi * 0.19 * t + 1.8))
    airL = bp_filter(pL, 1200, 3800, 2) * (0.55 + 0.45 * np.sin(2 * math.pi * 0.27 * t))
    airR = bp_filter(pR, 1250, 3900, 2) * (0.55 + 0.45 * np.sin(2 * math.pi * 0.23 * t + 2.1))

    full_L = 0.55 * lowL + 0.32 * midL + 0.12 * airL
    full_R = 0.55 * lowR + 0.32 * midR + 0.12 * airR
    wind = np.stack([full_L, full_R], axis=1)

    # Cold high wind variant for S16
    cold_L = 0.38 * bp_filter(bL, 70, 280, 2) + 0.45 * bp_filter(pL, 420, 1450, 3) + 0.22 * bp_filter(pL, 1800, 4800, 2)
    cold_R = 0.38 * bp_filter(bR, 75, 295, 2) + 0.45 * bp_filter(pR, 440, 1500, 3) + 0.22 * bp_filter(pR, 1850, 4900, 2)
    cold_wind = np.stack([cold_L, cold_R], axis=1)

    # Muffled smoke wind variant for S06 (f751..f840)
    muf_L = lp_filter(full_L, 380, 4)
    muf_R = lp_filter(full_R, 380, 4)
    muf_wind = np.stack([muf_L, muf_R], axis=1)

    # Piecewise envelope for main wind
    pts_t = [
        0.0, 0.4, 5.9,
        6.0, 11.9,
        12.0, 16.0, 21.0, 30.0,
        31.15, 31.30, 34.95, 35.10,
        39.95, 40.20, 43.9,
        44.0, 50.0, 55.0,
        58.5, 61.8, 62.42, 62.95,
        63.05, 67.0, 72.0, 79.99,
        80.00, 82.00, 88.00,
    ]
    pts_g = [
        0.0, 0.22, 0.22,
        0.30, 0.28,
        0.24, 0.32, 0.28, 0.26,
        0.24, 0.04, 0.04, 0.22,
        0.22, 0.26, 0.24,
        0.16, 0.14, 0.12,
        0.07, 0.025, 0.0, 0.0,
        0.14, 0.13, 0.15, 0.15,
        0.0, 0.0, 0.0,
    ]
    env_main = np.interp(t, pts_t, pts_g)

    # Muffled smoke window f751 (31.25s) .. f840 (35.0s)
    env_muf = np.interp(t, [0.0, 31.15, 31.30, 34.85, 35.10, 88.0], [0.0, 0.0, 0.26, 0.24, 0.0, 0.0])

    # Cold evening wind in S16 (f1969=82.00s .. f2101=87.50s)
    env_cold = np.interp(t, [0.0, 81.98, 82.60, 87.35, 87.50, 88.0], [0.0, 0.0, 0.34, 0.34, 0.0, 0.0])

    out = wind * env_main[:, None] + muf_wind * env_muf[:, None] + cold_wind * env_cold[:, None]
    return out


def add_lantern_breath(buf: np.ndarray):
    """Exact 0.8 Hz Lantern Breath swells peaking on §9.2 frames."""
    # (frame, gain, width_s, pan)
    peaks = [
        # S01 (f19 pre-ignition subtle, f49..109 distant tower, f139 gate+tower)
        (19, 0.04, 0.90, 0.0),
        (49, 0.16, 1.10, 0.0),
        (79, 0.20, 1.15, 0.0),
        (109, 0.22, 1.15, 0.0),
        (139, 0.30, 1.10, 0.0),
        # S09 (suck-in f1069-1093 dims f1082, rises as fire crosses bridge)
        (1082, 0.14, 1.05, 0.25),
        (1113, 0.22, 1.15, 0.35),
        (1143, 0.28, 1.15, 0.30),
        (1172, 0.32, 1.15, 0.20),
        # S10
        (1221, 0.26, 1.15, 0.35),
        (1250, 0.27, 1.15, 0.35),
        (1280, 0.28, 1.15, 0.35),
        (1311, 0.28, 1.15, 0.35),
        # S11 (f1494 trimmed slightly faster so 62.458..62.958 is dead silent!)
        (1344, 0.26, 1.15, 0.40),
        (1374, 0.26, 1.15, 0.40),
        (1404, 0.25, 1.15, 0.40),
        (1434, 0.24, 1.15, 0.40),
        (1464, 0.22, 1.10, 0.40),
        (1494, 0.18, 0.46, 0.40),  # peak at 62.208s -> ends by 62.44s!
        # S12
        (1524, 0.26, 1.10, -0.15),
        (1554, 0.28, 1.15, -0.15),
        (1584, 0.25, 1.15, -0.15),
        # S13
        (1611, 0.24, 1.15, 0.25),
        (1641, 0.25, 1.15, 0.25),
        (1670, 0.25, 1.15, 0.25),
        (1701, 0.26, 1.15, 0.25),
        # S14
        (1754, 0.22, 1.15, 0.35),
        (1785, 0.20, 1.15, 0.35),
        (1815, 0.18, 1.15, 0.35),
        (1844, 0.20, 1.15, 0.35),
        # S15
        (1898, 0.28, 1.00, 0.45),
    ]
    for fr, gain, width, pan in peaks:
        t_peak = f2t(fr)
        dur = width
        n = t2s(dur)
        t = np.linspace(-0.5 * dur, 0.5 * dur, n, endpoint=False)
        # Smooth breath swell centered at peak
        env = np.cos(math.pi * t / dur) ** 2
        # Low violet D1/A1/D2 drone + breathy filtered air
        base_t = t + t_peak
        drone = (
            0.55 * np.sin(2 * math.pi * 36.71 * base_t)
            + 0.30 * np.sin(2 * math.pi * 55.00 * base_t)
            + 0.22 * np.sin(2 * math.pi * 73.42 * base_t)
            + 0.10 * np.sin(2 * math.pi * 110.4 * base_t)
        )
        air = bp_filter(pink_noise(n), 180, 620, 3) * 0.42
        sig = (drone * 0.72 + air) * env
        add_mono(buf, t_peak - 0.5 * dur, sig, gain=gain, pan=pan)


def add_ward_arcs(buf: np.ndarray):
    """Exact 0.30s Ward Arc glass shimmer + low 'woong' on §9.2 frames (f1511 strictly omitted)."""
    ward_frames = [
        (1223, 0.35), (1265, 0.35), (1306, 0.35),
        (1344, 0.42), (1386, 0.42), (1427, 0.42), (1469, 0.42),
        # f1511 strictly absent before f1512 contact!
        (1553, -0.20), (1594, -0.20),
        (1632, 0.30), (1673, 0.30), (1715, 0.30),
    ]
    dur = 0.30
    n = t2s(dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    env = np.sin(math.pi * t / dur) ** 1.4
    for fr, pan in ward_frames:
        # Crystalline glass tremor (minor-ninth violet shimmer) + low 146.8 Hz hum
        trem = 0.75 + 0.25 * np.sin(2 * math.pi * 28.0 * t)
        glass = (
            0.35 * np.sin(2 * math.pi * 1174.66 * t)
            + 0.28 * np.sin(2 * math.pi * 1765.0 * t)
            + 0.20 * np.sin(2 * math.pi * 2492.0 * t)
        ) * trem
        woong = (
            0.60 * np.sin(2 * math.pi * 146.83 * t)
            + 0.30 * np.sin(2 * math.pi * 220.0 * t)
        )
        sig = (woong * 0.65 + glass * 0.35) * env
        add_mono(buf, f2t(fr), sig, gain=0.18, pan=pan)


def add_sun_tone_motifs(buf: np.ndarray):
    """Glass harmonics + high bowed string harmonics tracking sunlight & sword charge."""
    # 1. S01 Opening high Sun tone (0.2s - 6.0s)
    dur = 5.8
    n = t2s(dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    e = env_ad(n, 1.2, 0.8)
    s1 = (
        0.45 * np.sin(2 * math.pi * 1174.66 * t)
        + 0.35 * np.sin(2 * math.pi * 1760.00 * t)
        + 0.20 * np.sin(2 * math.pi * 2349.32 * t)
    ) * (0.88 + 0.12 * np.sin(2 * math.pi * 1.4 * t)) * e
    add_mono(buf, 0.2, s1, gain=0.065, pan=-0.25)

    # 2. S02 First spark ping at f196 (8.125s) -> warm Sun tone single harmonic opens
    n_p = t2s(1.6)
    tp = np.linspace(0.0, 1.6, n_p, endpoint=False)
    ping = (
        0.55 * np.sin(2 * math.pi * 2349.32 * tp) * np.exp(-tp * 5.2)
        + 0.35 * np.sin(2 * math.pi * 3520.00 * tp) * np.exp(-tp * 7.5)
        + 0.20 * np.sin(2 * math.pi * 4698.63 * tp) * np.exp(-tp * 9.0)
    )
    add_mono(buf, f2t(196), ping, gain=0.26, pan=-0.10)

    n_h = t2s(3.8)
    th = np.linspace(0.0, 3.8, n_h, endpoint=False)
    sun2 = (0.6 * np.sin(2 * math.pi * 1174.66 * th) + 0.4 * np.sin(2 * math.pi * 1760.0 * th)) * env_ad(n_h, 0.35, 0.9)
    add_mono(buf, f2t(196), sun2, gain=0.08, pan=-0.15)

    # 3. S08 Sun returns at 41.50s (f997) -> rising golden harmonic charge
    dur8 = 2.50
    n8 = t2s(dur8)
    t8 = np.linspace(0.0, dur8, n8, endpoint=False)
    sw8 = (
        0.55 * synth_sine_sweep(dur8, 880.0, 1174.66)
        + 0.35 * synth_sine_sweep(dur8, 1318.5, 1760.0)
        + 0.18 * synth_sine_sweep(dur8, 1760.0, 2349.3)
    ) * env_ad(n8, 0.45, 0.65)
    add_mono(buf, 41.50, sw8, gain=0.11, pan=-0.20)

    # 4. S11 Rising thin high-string tension harmonic (58.00s -> 62.42s, cuts before 0.5s silence!)
    dur11 = 4.42
    n11 = t2s(dur11)
    t11 = np.linspace(0.0, dur11, n11, endpoint=False)
    env11 = np.linspace(0.0, 1.0, n11) ** 1.6
    # Fast clean taper at very end (62.38..62.42) so zero click
    fade_n = t2s(0.04)
    env11[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    ten = (
        0.65 * synth_sine_sweep(dur11, 1318.5, 1480.0)
        + 0.35 * synth_sine_sweep(dur11, 2637.0, 2960.0)
    ) * (0.9 + 0.1 * np.sin(2 * math.pi * 5.2 * t11)) * env11
    add_mono(buf, 58.00, ten, gain=0.075, pan=0.0)

    # 5. S13 Thin half-chord Sun tone (69.0s -> 72.0s)
    dur13 = 3.0
    n13 = t2s(dur13)
    t13 = np.linspace(0.0, dur13, n13, endpoint=False)
    half_sun = (
        0.62 * np.sin(2 * math.pi * 587.33 * t13)
        + 0.38 * np.sin(2 * math.pi * 880.00 * t13)
    ) * env_ad(n13, 0.7, 0.6)
    add_mono(buf, 69.00, half_sun, gain=0.075, pan=-0.30)

    # 6. S14 Charging crescendo (f1769=73.667s -> f1817=75.667s)
    dur14 = f2t(1817) - f2t(1769)
    n14 = t2s(dur14)
    t14 = np.linspace(0.0, dur14, n14, endpoint=False)
    env14 = (np.linspace(0.15, 1.0, n14) ** 2.0) * env_ad(n14, 0.15, 0.03)
    charge14 = (
        0.40 * synth_sine_sweep(dur14, 587.33, 1174.66)
        + 0.35 * synth_sine_sweep(dur14, 880.00, 1760.00)
        + 0.25 * synth_sine_sweep(dur14, 1174.66, 2349.32)
        + 0.15 * synth_sine_sweep(dur14, 1479.98, 2959.96)
    ) * env14
    add_mono(buf, f2t(1769), charge14, gain=0.22, pan=-0.10)

    # 7. f1817 (75.6667s): BRIGHTEST PURE WHITE-GOLD CRYSTALLINE BELL CHORD IN THE FILM!
    dur_b = 3.6
    nb = t2s(dur_b)
    tb = np.linspace(0.0, dur_b, nb, endpoint=False)
    # Pure radiant D-major crystalline bell partials + glass shimmer
    bell_freqs = [
        (587.33, 0.32, 1.1),    # D5
        (739.99, 0.24, 1.3),    # F#5
        (880.00, 0.28, 1.2),    # A5
        (1174.66, 0.36, 1.5),   # D6
        (1479.98, 0.28, 1.8),   # F#6
        (1760.00, 0.26, 2.0),   # A6
        (2349.32, 0.24, 2.5),   # D7
        (2959.96, 0.16, 3.2),   # F#7
        (3520.00, 0.14, 3.8),   # A7
        (4698.63, 0.10, 4.8),   # D8 crystal sparkle
    ]
    bell_L = np.zeros(nb)
    bell_R = np.zeros(nb)
    atk = np.minimum(1.0, tb / 0.008)
    for idx, (freq, amp, dec) in enumerate(bell_freqs):
        # Slight stereo detune for luminous theatrical shimmer
        sL = amp * np.sin(2 * math.pi * (freq * (1.0 - 0.0005 * (idx % 2))) * tb) * np.exp(-tb * dec)
        sR = amp * np.sin(2 * math.pi * (freq * (1.0 + 0.0005 * (idx % 2))) * tb) * np.exp(-tb * dec)
        bell_L += sL
        bell_R += sR
    # Delicate crystal strike transient
    strike = bp_filter(rng.standard_normal(nb), 2600, 7500, 3) * np.exp(-tb * 45.0) * 0.28
    bell_stereo = np.stack([(bell_L + strike) * atk, (bell_R + strike) * atk], axis=1)
    bell_stereo /= (np.max(np.abs(bell_stereo)) + 1e-9)
    add_stereo(buf, f2t(1817), bell_stereo, gain=0.58)


def add_shot_foley(buf: np.ndarray):
    """Every frame-synced dramatic sound effect across S01..S16."""

    # --- S01 (0:00 - 0:06) ---
    # Distant army murmur on salt plain
    n_m1 = t2s(5.9)
    murmur = bp_filter(pink_noise(n_m1), 160, 520, 3) * env_ad(n_m1, 0.8, 0.6)
    add_mono(buf, 0.0, murmur, gain=0.07, pan=-0.25)

    # f40 (1.625s): Distant deep glass lantern BOOM + violet ignition
    n_b40 = t2s(2.4)
    t_b40 = np.linspace(0.0, 2.4, n_b40, endpoint=False)
    boom40 = (
        0.75 * synth_sine_sweep(2.4, 82.0, 34.0) * np.exp(-t_b40 * 2.1)
        + 0.35 * np.sin(2 * math.pi * 293.66 * t_b40) * np.exp(-t_b40 * 3.8)
        + 0.25 * bp_filter(brown_noise(n_b40), 40, 260, 3) * np.exp(-t_b40 * 2.4)
    ) * np.minimum(1.0, t_b40 / 0.015)
    add_mono(buf, f2t(40), boom40, gain=0.52, pan=0.05)

    # f40-133 (1.625s - 5.500s): Descending crystal seam glissando + 4 crow flock bursts
    dur_g = f2t(133) - f2t(40)
    ng = t2s(dur_g)
    gliss = (
        0.55 * synth_sine_sweep(dur_g, 2480.0, 520.0)
        + 0.30 * synth_sine_sweep(dur_g, 3720.0, 780.0)
        + 0.15 * synth_sine_sweep(dur_g, 1240.0, 260.0)
    ) * env_ad(ng, 0.15, 0.25)
    add_mono(buf, f2t(40), gliss, gain=0.14, pan=0.05)

    # Salt-crow bursts following seam downward
    for ci, (t_crow, pan_c) in enumerate([(2.15, -0.35), (2.95, 0.40), (3.80, -0.25), (4.65, 0.30)]):
        dur_c = 1.15
        nc = t2s(dur_c)
        tc = np.linspace(0.0, dur_c, nc, endpoint=False)
        # Rapid wing-flapping flutter (9-13 Hz AM on mid-low noise)
        wings = bp_filter(pink_noise(nc), 180, 950, 3) * (0.5 + 0.5 * np.sin(2 * math.pi * (10.5 + ci) * tc)) ** 2
        # Harsh distant crow caw bursts
        caw = np.zeros(nc)
        for k in range(5):
            st = t2s(0.08 + k * 0.17 + rng.uniform(0, 0.04))
            ln = t2s(0.11)
            if st + ln < nc:
                tt = np.linspace(0, 0.11, ln, endpoint=False)
                f0 = rng.uniform(820, 1080)
                c = (np.sin(2 * math.pi * f0 * tt) + 0.6 * np.sin(2 * math.pi * 2.02 * f0 * tt)
                     + 0.4 * np.sin(2 * math.pi * 3.05 * f0 * tt))
                c = bp_filter(c + 0.3 * rng.standard_normal(ln), 650, 2800, 2)
                caw[st : st + ln] += c * np.sin(math.pi * tt / 0.11)
        flock = (wings * 0.65 + caw * 0.35) * env_ad(nc, 0.12, 0.45)
        add_panning_mono(buf, t_crow, flock, gain=0.22, pan0=pan_c, pan1=pan_c * 1.4)

    # f134 (5.542s): Gate flame ignition deep WHOOSH
    n_g134 = t2s(0.85)
    tg = np.linspace(0.0, 0.85, n_g134, endpoint=False)
    whoosh134 = bp_filter(brown_noise(n_g134), 60, 480, 3) * (np.sin(math.pi * (tg / 0.85) ** 0.6) ** 1.5)
    whoosh134 += 0.35 * synth_sine_sweep(0.85, 110.0, 48.0) * np.exp(-tg * 3.5)
    add_mono(buf, f2t(134), whoosh134, gain=0.45, pan=0.0)

    # --- S02 (0:06 - 0:12) ---
    # Cloth flutter + armor creak
    n_c2 = t2s(5.8)
    tc2 = np.linspace(0.0, 5.8, n_c2, endpoint=False)
    cloth = bp_filter(pink_noise(n_c2), 180, 1200, 2) * (0.4 + 0.6 * np.maximum(0, np.sin(2 * math.pi * 3.7 * tc2))) * env_ad(n_c2, 0.2, 0.3)
    add_mono(buf, 6.0, cloth, gain=0.12, pan=-0.30)

    # f148-168 (6.125s - 6.958s): Crystal sunglass sword draw + swift swing whoosh
    dur_sw = 0.85
    nsw = t2s(dur_sw)
    tsw = np.linspace(0.0, dur_sw, nsw, endpoint=False)
    scrape = (
        bp_filter(pink_noise(nsw), 1800, 6200, 3) * 0.45
        + 0.35 * synth_sine_sweep(dur_sw, 1650.0, 2650.0)
        + 0.22 * synth_sine_sweep(dur_sw, 3300.0, 5100.0)
    ) * env_ad(nsw, 0.08, 0.14)
    add_panning_mono(buf, f2t(148), scrape, gain=0.25, pan0=-0.25, pan1=0.15)
    # Air swing whoosh at end of draw (6.80s - 7.35s)
    n_wh = t2s(0.55)
    twh = np.linspace(0.0, 0.55, n_wh, endpoint=False)
    swing = bp_filter(pink_noise(n_wh), 220, 1400, 2) * (np.sin(math.pi * twh / 0.55) ** 2)
    add_panning_mono(buf, 6.80, swing, gain=0.28, pan0=0.25, pan1=-0.10)

    # 7.40s - 8.70s: Wave of bronze mirror shields rising every 0.15s from back to front
    for i in range(9):
        t_sh = 7.40 + i * 0.15
        n_sh = t2s(0.32)
        tsh = np.linspace(0.0, 0.32, n_sh, endpoint=False)
        # Bronze metallic resonance + clatter
        f_base = 420 + i * 35 + rng.uniform(-15, 15)
        ring = (
            0.45 * np.sin(2 * math.pi * f_base * tsh)
            + 0.32 * np.sin(2 * math.pi * f_base * 2.41 * tsh)
            + 0.22 * np.sin(2 * math.pi * f_base * 3.85 * tsh)
            + 0.30 * bp_filter(rng.standard_normal(n_sh), 900, 4200, 2)
        ) * np.exp(-tsh * 11.0) * np.minimum(1.0, tsh / 0.01)
        g_sh = 0.08 + 0.022 * i
        pan_sh = rng.uniform(-0.65, 0.65)
        add_mono(buf, t_sh, ring, gain=g_sh, pan=pan_sh)

    # f211 (8.750s): Single deep orchestral frame drum opening crane shot
    n_fd = t2s(1.6)
    tfd = np.linspace(0.0, 1.6, n_fd, endpoint=False)
    fdrum = (
        0.80 * synth_sine_sweep(1.6, 105.0, 46.0) * np.exp(-tfd * 3.2)
        + 0.30 * bp_filter(rng.standard_normal(n_fd), 80, 420, 2) * np.exp(-tfd * 14.0)
    ) * np.minimum(1.0, tfd / 0.004)
    add_mono(buf, f2t(211), fdrum, gain=0.58, pan=0.0)

    # 9.50s - 12.00s: Army answering shout (echoing Gorvan f229) + metallic shield glints
    n_ans = t2s(1.8)
    t_ans = np.linspace(0.0, 1.8, n_ans, endpoint=False)
    crowd_ans = (
        bp_filter(pink_noise(n_ans), 240, 950, 3) * 0.65
        + bp_filter(pink_noise(n_ans), 950, 2100, 2) * 0.35
    ) * (np.sin(math.pi * (t_ans / 1.8) ** 0.7) ** 1.4)
    add_mono(buf, 10.25, crowd_ans, gain=0.18, pan=-0.20)
    add_mono(buf, 10.35, crowd_ans, gain=0.16, pan=0.25)

    for g_t in np.linspace(9.55, 11.85, 11):
        ngl = t2s(0.22)
        tgl = np.linspace(0.0, 0.22, ngl, endpoint=False)
        fg = rng.uniform(2200, 4400)
        glint = (np.sin(2 * math.pi * fg * tgl) + 0.5 * np.sin(2 * math.pi * fg * 1.5 * tgl)) * np.exp(-tgl * 18.0)
        add_mono(buf, g_t, glint, gain=0.06, pan=rng.uniform(-0.8, 0.8))

    # --- S03 (0:12 - 0:16) ---
    # Dry rushing tide of 6,400 breathless Faded pouring over canyon rim
    n_f3 = t2s(4.0)
    t_f3 = np.linspace(0.0, 4.0, n_f3, endpoint=False)
    faded_rush_L = bp_filter(pink_noise(n_f3), 350, 3200, 2) * np.interp(t_f3, [0, 1.5, 3.8, 4.0], [0.15, 0.55, 0.72, 0.5])
    faded_rush_R = bp_filter(pink_noise(n_f3), 380, 3400, 2) * np.interp(t_f3, [0, 1.5, 3.8, 4.0], [0.15, 0.55, 0.72, 0.5])
    add_stereo(buf, 12.0, np.stack([faded_rush_L, faded_rush_R], axis=1), gain=0.22)

    # 5 massive basalt golem stone-grinding heaves
    for gi, (gt, gpan) in enumerate([(12.25, -0.55), (12.90, -0.25), (13.60, 0.05), (14.30, 0.35), (15.00, 0.60)]):
        dur_gr = 0.95
        ngr = t2s(dur_gr)
        tgr = np.linspace(0.0, dur_gr, ngr, endpoint=False)
        grind = (
            bp_filter(brown_noise(ngr), 35, 220, 3) * 0.75
            + bp_filter(pink_noise(ngr), 220, 880, 3) * (0.4 + 0.6 * np.sin(2 * math.pi * (14 + gi * 2) * tgr) ** 2) * 0.35
        ) * env_ad(ngr, 0.18, 0.32)
        add_mono(buf, gt, grind, gain=0.38, pan=gpan)

    # --- S04 (0:16 - 0:21) ---
    # 16.00-17.00s: Massive dish rotation gear prep
    n_gear = t2s(1.0)
    tgear = np.linspace(0.0, 1.0, n_gear, endpoint=False)
    ratchet = bp_filter(pink_noise(n_gear), 180, 1400, 3) * (0.35 + 0.65 * (np.sin(2 * math.pi * 8.0 * tgear) > 0.3))
    gear_low = bp_filter(brown_noise(n_gear), 55, 240, 3)
    add_mono(buf, 16.0, (ratchet * 0.45 + gear_low * 0.65) * env_ad(n_gear, 0.15, 0.1), gain=0.32, pan=0.0)

    # f409 (17.000s): 12 bronze dishes turn in unison (groan) + sharp ignition SHIIK
    n_br = t2s(0.65)
    tbr = np.linspace(0.0, 0.65, n_br, endpoint=False)
    bronze_turn = (
        0.55 * synth_sine_sweep(0.65, 130.0, 195.0)
        + 0.35 * bp_filter(brown_noise(n_br), 70, 420, 3)
        + 0.45 * hp_filter(pink_noise(n_br), 2400, 3) * np.exp(-tbr * 6.0)
    ) * env_ad(n_br, 0.02, 0.25)
    add_mono(buf, f2t(409), bronze_turn, gain=0.52, pan=0.0)

    # f409-489 (17.000s - 20.333s): Blazing converged 12-dish beam + RIGHT-TO-LEFT salt-powder crackle chain!
    dur_bm = f2t(489) - f2t(409)  # 3.333s
    nbm = t2s(dur_bm)
    tbm = np.linspace(0.0, dur_bm, nbm, endpoint=False)
    # Pitch drops in final 0.42s (f479-489)
    fade_idx = t2s(dur_bm - 0.42)
    freq_env = np.ones(nbm)
    freq_env[fade_idx:] = np.linspace(1.0, 0.55, nbm - fade_idx)
    phase_bm = 2.0 * math.pi * np.cumsum(1174.66 * freq_env) / SR
    beam_tone = (0.50 * np.sin(phase_bm) + 0.30 * np.sin(1.5 * phase_bm) + 0.20 * np.sin(2.0 * phase_bm))
    beam_sizzle = bp_filter(pink_noise(nbm), 900, 6800, 2) * 0.55 + bp_filter(brown_noise(nbm), 70, 340, 3) * 0.55
    beam_env = env_ad(nbm, 0.06, 0.42)
    add_panning_mono(buf, f2t(409), (beam_tone * 0.45 + beam_sizzle * 0.65) * beam_env, gain=0.42, pan0=0.75, pan1=-0.75)

    # Chain of crisp powdery bursts (파삭) sweeping RIGHT -> LEFT
    for k in range(22):
        frac = k / 21.0
        tk = f2t(409) + 0.12 + frac * (dur_bm - 0.45)
        pk = 0.85 - 1.70 * frac  # RIGHT (+0.85) to LEFT (-0.85)!
        npop = t2s(0.14)
        tpop = np.linspace(0.0, 0.14, npop, endpoint=False)
        pop = bp_filter(rng.standard_normal(npop), 1600, 8200, 2) * np.exp(-tpop * 32.0)
        add_mono(buf, tk, pop, gain=0.22 + 0.06 * rng.random(), pan=pk)

    # --- S05 (0:21 - 0:30) ---
    # Rising aerial battle roar
    n_b5 = t2s(9.0)
    t_b5 = np.linspace(0.0, 9.0, n_b5, endpoint=False)
    roar_env = np.interp(t_b5, [0.0, 0.9, 1.1, 4.8, 5.2, 8.6, 9.0], [0.18, 0.35, 0.80, 0.72, 0.95, 0.70, 0.45])
    roarL = bp_filter(pink_noise(n_b5), 180, 1900, 2) * roar_env
    roarR = bp_filter(pink_noise(n_b5), 200, 2100, 2) * roar_env
    add_stereo(buf, 21.0, np.stack([roarL, roarR], axis=1), gain=0.24)

    # f529 (22.000s): Massive stereo battlefield shield-wall CRASH spreading center -> wide L/R
    n_c529 = t2s(1.6)
    tc5 = np.linspace(0.0, 1.6, n_c529, endpoint=False)
    crash_c = (
        0.85 * synth_sine_sweep(1.6, 120.0, 32.0) * np.exp(-tc5 * 3.0)
        + 0.55 * bp_filter(rng.standard_normal(n_c529), 300, 4500, 2) * np.exp(-tc5 * 5.2)
        + 0.30 * np.sin(2 * math.pi * 640 * tc5) * np.exp(-tc5 * 9.0)
    ) * np.minimum(1.0, tc5 / 0.004)
    add_mono(buf, f2t(529), crash_c, gain=0.65, pan=0.0)
    # Rippling secondary impacts spreading outward L and R
    for k in range(1, 7):
        dt = k * 0.14
        n_s = t2s(0.45)
        ts = np.linspace(0.0, 0.45, n_s, endpoint=False)
        hit = (bp_filter(rng.standard_normal(n_s), 220, 3800, 2) + 0.5 * synth_sine_sweep(0.45, 95, 38)) * np.exp(-ts * 8.5)
        add_mono(buf, f2t(529) + dt, hit, gain=0.34 * (1 - 0.10 * k), pan=-min(0.95, 0.16 * k))
        add_mono(buf, f2t(529) + dt + 0.03, hit, gain=0.34 * (1 - 0.10 * k), pan=min(0.95, 0.16 * k))

    # f625 (26.000s): Cavalry thunder (galloping hooves from northern flank) + impact!
    for k in range(28):
        th = 24.4 + k * 0.115 + rng.uniform(-0.015, 0.015)
        nh = t2s(0.09)
        tt = np.linspace(0.0, 0.09, nh, endpoint=False)
        hoof = (0.7 * synth_sine_sweep(0.09, 130, 52) + 0.4 * bp_filter(rng.standard_normal(nh), 150, 900, 2)) * np.exp(-tt * 34.0)
        frac = min(1.0, k / 18.0)
        add_mono(buf, th, hoof, gain=0.14 + 0.24 * frac, pan=-0.85 + 0.65 * frac)
    # Cavalry flank collision at f625 (26.000s)
    n_cav = t2s(1.4)
    tcav = np.linspace(0.0, 1.4, n_cav, endpoint=False)
    cav_hit = (0.85 * synth_sine_sweep(1.4, 115.0, 34.0) * np.exp(-tcav * 2.8)
               + 0.50 * bp_filter(rng.standard_normal(n_cav), 250, 3600, 2) * np.exp(-tcav * 4.5))
    add_mono(buf, f2t(625), cav_hit, gain=0.60, pan=-0.25)

    # --- S06 (0:30 - 0:35) ---
    # Close urgent running footsteps + armor clink along scorched corridor
    for k in range(18):
        tf = 30.05 + k * 0.275
        if tf >= 34.9:
            break
        nf = t2s(0.11)
        tt = np.linspace(0.0, 0.11, nf, endpoint=False)
        step = (0.55 * bp_filter(rng.standard_normal(nf), 120, 850, 2) + 0.35 * bp_filter(rng.standard_normal(nf), 1200, 4200, 2)) * np.exp(-tt * 28.0)
        if tf >= f2t(751):
            step = lp_filter(step, 520, 3)  # Muffled inside smoke!
        add_mono(buf, tf, step, gain=0.22, pan=-0.18 if k % 2 == 0 else 0.18)

    # f751 (31.250s): Smoke swallows sun — low muffled thud/drop
    n_sm = t2s(0.7)
    tsm = np.linspace(0.0, 0.7, n_sm, endpoint=False)
    sm_drop = lp_filter(brown_noise(n_sm), 220, 3) * env_ad(n_sm, 0.08, 0.45)
    add_mono(buf, f2t(751), sm_drop, gain=0.35, pan=0.0)

    # f778 (32.375s): Bowstring TWANG + upward whistling arrow
    n_bow = t2s(0.28)
    tbow = np.linspace(0.0, 0.28, n_bow, endpoint=False)
    twang = (0.65 * synth_sine_sweep(0.28, 290.0, 210.0) + 0.35 * np.sin(2 * math.pi * 620.0 * tbow)) * np.exp(-tbow * 14.0)
    add_mono(buf, f2t(778), twang, gain=0.45, pan=0.25)
    n_arr = t2s(0.16)
    arr = bp_filter(pink_noise(n_arr), 1800, 4600, 3) * env_ad(n_arr, 0.02, 0.05) + 0.25 * synth_sine_sweep(0.16, 1600, 2800) * env_ad(n_arr, 0.02, 0.05)
    add_mono(buf, f2t(778) + 0.02, arr, gain=0.26, pan=0.25)

    # f781 (32.500s): Cold white crystal star-flare PING! + high-passed airy white glow
    n_fl = t2s(1.3)
    tfl = np.linspace(0.0, 1.3, n_fl, endpoint=False)
    flare_ping = (
        0.50 * np.sin(2 * math.pi * 2637.0 * tfl) * np.exp(-tfl * 4.5)
        + 0.38 * np.sin(2 * math.pi * 3951.0 * tfl) * np.exp(-tfl * 5.8)
        + 0.25 * np.sin(2 * math.pi * 5274.0 * tfl) * np.exp(-tfl * 7.5)
        + 0.35 * hp_filter(pink_noise(n_fl), 2800, 3) * np.exp(-tfl * 3.2)
    ) * np.minimum(1.0, tfl / 0.003)
    add_mono(buf, f2t(781), flare_ping, gain=0.48, pan=0.30)

    # --- S07 (0:35 - 0:40) ---
    # Golem stone friction + violet chain hum (35.0 - 39.75s)
    n_g7 = t2s(4.7)
    tg7 = np.linspace(0.0, 4.7, n_g7, endpoint=False)
    golem_bed = (bp_filter(brown_noise(n_g7), 35, 190, 3) * 0.65
                 + 0.20 * np.sin(2 * math.pi * 98.0 * tg7) * (0.7 + 0.3 * np.sin(2 * math.pi * 4.0 * tg7))) * env_ad(n_g7, 0.2, 0.15)
    add_mono(buf, 35.0, golem_bed, gain=0.26, pan=0.15)

    # f875 (36.417s): Golem fist earth-shattering ground SLAM + salt debris
    n_f875 = t2s(1.2)
    tf8 = np.linspace(0.0, 1.2, n_f875, endpoint=False)
    slam = (
        0.90 * synth_sine_sweep(1.2, 95.0, 26.0) * np.exp(-tf8 * 3.4)
        + 0.55 * bp_filter(rng.standard_normal(n_f875), 140, 2800, 2) * np.exp(-tf8 * 6.5)
    ) * np.minimum(1.0, tf8 / 0.003)
    add_mono(buf, f2t(875), slam, gain=0.70, pan=0.10)
    # Salt shards spraying
    for k in range(10):
        ns = t2s(0.08)
        ts = np.linspace(0.0, 0.08, ns, endpoint=False)
        sh = bp_filter(rng.standard_normal(ns), 1800, 7200, 2) * np.exp(-ts * 40.0)
        add_mono(buf, f2t(875) + 0.06 + k * 0.045, sh, gain=0.14, pan=rng.uniform(-0.7, 0.7))

    # f896 - f954 (37.292s - 39.708s): Reflected sunbeam sustain + 24 incandescent glass chain ticks!
    dur_ref = f2t(955) - f2t(896)  # 2.458s
    nref = t2s(dur_ref)
    tref = np.linspace(0.0, dur_ref, nref, endpoint=False)
    ref_beam = (
        0.45 * synth_sine_sweep(dur_ref, 880.0, 1318.5)
        + 0.35 * synth_sine_sweep(dur_ref, 1760.0, 2637.0)
        + 0.25 * bp_filter(pink_noise(nref), 1500, 5500, 2)
    ) * env_ad(nref, 0.05, 0.08)
    add_panning_mono(buf, f2t(896), ref_beam, gain=0.26, pan0=-0.45, pan1=0.20)

    # 24 individual chain links glowing incandescent white (0.10s apart)
    for k in range(24):
        tk = f2t(896) + k * 0.10
        if tk >= f2t(955):
            break
        ntk = t2s(0.16)
        ttk = np.linspace(0.0, 0.16, ntk, endpoint=False)
        f_link = 1560.0 * (1.032 ** k)  # Rising crystalline chime tension!
        tick = (0.65 * np.sin(2 * math.pi * f_link * ttk) + 0.35 * np.sin(2 * math.pi * f_link * 2.12 * ttk)) * np.exp(-ttk * 22.0)
        add_mono(buf, tk, tick, gain=0.16 + 0.006 * k, pan=0.15 + rng.uniform(-0.15, 0.15))

    # f897-911 (37.333s - 37.917s): Whip-tilt wind whoosh
    n_wt = t2s(0.58)
    twt = np.linspace(0.0, 0.58, n_wt, endpoint=False)
    whip = bp_filter(pink_noise(n_wt), 220, 1500, 2) * (np.sin(math.pi * twt / 0.58) ** 2)
    add_mono(buf, f2t(897), whip, gain=0.22, pan=0.0)

    # f955 (39.750s): Chain SNAP + colossal basalt boulder collapse!
    n_sn = t2s(1.15)
    tsn = np.linspace(0.0, 1.15, n_sn, endpoint=False)
    chain_snap = (
        0.55 * np.sin(2 * math.pi * 2400 * tsn) * np.exp(-tsn * 18.0)
        + 0.45 * np.sin(2 * math.pi * 3820 * tsn) * np.exp(-tsn * 22.0)
        + 0.85 * synth_sine_sweep(1.15, 110.0, 28.0) * np.exp(-tsn * 2.6)
        + 0.65 * bp_filter(brown_noise(n_sn), 50, 950, 2) * np.exp(-tsn * 2.4)
    ) * np.minimum(1.0, tsn / 0.003)
    add_mono(buf, f2t(955), chain_snap, gain=0.68, pan=0.15)
    # Cascading falling boulders
    for k in range(14):
        tb = f2t(955) + 0.08 + k * 0.065 + rng.uniform(0, 0.03)
        nb = t2s(0.24)
        tt = np.linspace(0.0, 0.24, nb, endpoint=False)
        rock = (0.65 * synth_sine_sweep(0.24, rng.uniform(75, 140), 30) + 0.45 * bp_filter(rng.standard_normal(nb), 120, 1400, 2)) * np.exp(-tt * 11.0)
        add_mono(buf, tb, rock, gain=0.28 * (1 - 0.04 * k), pan=rng.uniform(-0.65, 0.75))

    # --- S08 (0:40 - 0:44) ---
    # Footsteps exiting rubble onto hexagonal plaza
    for k in range(8):
        nf = t2s(0.10)
        tt = np.linspace(0.0, 0.10, nf, endpoint=False)
        st = bp_filter(rng.standard_normal(nf), 240, 2600, 2) * np.exp(-tt * 30.0)
        add_mono(buf, 40.20 + k * 0.44, st, gain=0.14, pan=-0.25 if k % 2 == 0 else -0.10)

    # 42.50 - 44.00s: Deep low architectural fortress reveal pad
    n_p8 = t2s(1.6)
    tp8 = np.linspace(0.0, 1.6, n_p8, endpoint=False)
    pad8 = (
        0.55 * np.sin(2 * math.pi * 36.71 * tp8)
        + 0.35 * np.sin(2 * math.pi * 73.42 * tp8)
        + 0.20 * np.sin(2 * math.pi * 110.00 * tp8)
    ) * env_ad(n_p8, 0.45, 0.40)
    add_mono(buf, 42.45, pad8, gain=0.30, pan=0.0)

    # --- S09 (0:44 - 0:50) ---
    # f1069-1093 (44.500s - 45.500s): REVERSE-FLAME INHALE!
    n_rev = t2s(1.0)
    trev = np.linspace(0.0, 1.0, n_rev, endpoint=False)
    raw_fl = (bp_filter(brown_noise(n_rev), 70, 520, 3) * 0.65 + bp_filter(pink_noise(n_rev), 450, 2400, 2) * 0.45) * np.exp(-trev * 3.8)
    rev_fl = raw_fl[::-1] * env_ad(n_rev, 0.08, 0.03)  # Reversed vacuum suck!
    rev_fl += 0.28 * synth_sine_sweep(1.0, 62.0, 260.0) * (np.linspace(0, 1, n_rev) ** 2.2) * env_ad(n_rev, 0.05, 0.02)
    add_mono(buf, f2t(1069), rev_fl, gain=0.48, pan=0.15)

    # f1081-1153 (45.000s - 48.000s): Violet fire-ribbon rolling across stone bridge (sweeps closer!)
    dur_br = f2t(1153) - f2t(1081)  # 3.0s
    nbr = t2s(dur_br)
    tbr = np.linspace(0.0, dur_br, nbr, endpoint=False)
    bridge_rumble = (
        bp_filter(brown_noise(nbr), 42, 260, 3) * 0.72
        + bp_filter(pink_noise(nbr), 260, 1100, 3) * (0.6 + 0.4 * np.sin(2 * math.pi * 3.2 * tbr)) * 0.35
    ) * (np.linspace(0.25, 1.0, nbr) ** 1.3) * env_ad(nbr, 0.25, 0.20)
    add_panning_mono(buf, f2t(1081), bridge_rumble, gain=0.40, pan0=0.75, pan1=0.20)

    # f1153-1189 (48.000s - 49.500s): Seluan condensation — layered haunting dark choir + 3,200 slate scale clicks!
    dur_cd = f2t(1189) - f2t(1153)  # 1.50s
    ncd = t2s(dur_cd)
    tcd = np.linspace(0.0, dur_cd, ncd, endpoint=False)
    # Dark vocal formant choir chord (D2, A2, D3, F3, Bb3 eerie dark minor)
    choir = np.zeros(ncd)
    for freq, amp in [(73.42, 0.32), (110.0, 0.28), (146.83, 0.26), (174.61, 0.22), (233.08, 0.16), (293.66, 0.14)]:
        vib = 1.0 + 0.008 * np.sin(2 * math.pi * (4.2 + freq * 0.01) * tcd)
        ph = 2 * math.pi * np.cumsum(freq * vib) / SR
        choir += amp * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
    choir = bp_filter(choir, 90, 1400, 2) * (np.linspace(0.1, 1.0, ncd) ** 1.6) * env_ad(ncd, 0.15, 0.15)
    add_mono(buf, f2t(1153), choir, gain=0.34, pan=0.25)

    # Interlocking dry slate-scale clicks rising bottom-to-top
    for k in range(36):
        tk = f2t(1153) + (k / 36.0) * dur_cd
        nk = t2s(0.035)
        ttk = np.linspace(0.0, 0.035, nk, endpoint=False)
        clk = bp_filter(rng.standard_normal(nk), 900 + k * 60, 2400 + k * 90, 3) * np.exp(-ttk * 95.0)
        add_mono(buf, tk, clk, gain=0.14, pan=0.25 + rng.uniform(-0.2, 0.2))

    # f1189 (49.500s): Materialization deep bass completion impact
    n_c1189 = t2s(1.1)
    tc11 = np.linspace(0.0, 1.1, n_c1189, endpoint=False)
    comp = synth_sine_sweep(1.1, 72.0, 32.0) * np.exp(-tc11 * 3.0) * np.minimum(1.0, tc11 / 0.008)
    add_mono(buf, f2t(1189), comp, gain=0.52, pan=0.20)

    # f1177-1201 (49.000s - 50.000s): Gate flame reignites behind him
    n_re = t2s(0.95)
    tre = np.linspace(0.0, 0.95, n_re, endpoint=False)
    reig = bp_filter(brown_noise(n_re), 55, 420, 3) * (np.sin(math.pi * (tre / 0.95) ** 0.65) ** 1.5)
    add_mono(buf, f2t(1177), reig, gain=0.30, pan=0.35)

    # --- S10 (0:50 - 0:55) ---
    # Very quiet measured 1 m/s footsteps (~1.1 Hz) on hexagonal salt-stone
    for k in range(6):
        tf = 50.35 + k * 0.88
        nf = t2s(0.09)
        tt = np.linspace(0.0, 0.09, nf, endpoint=False)
        st = bp_filter(rng.standard_normal(nf), 260, 2200, 2) * np.exp(-tt * 34.0)
        add_mono(buf, tf, st, gain=0.09, pan=-0.45)

    # --- S11 -> f1512 (1:02.958s): 0.500s TOTAL SILENCE -> SINGLE DRY GLASS TICK ---
    # (Silence gate applied cleanly in post-pass on foley buffer for 62.458s .. 62.958s!)
    n_tick = t2s(0.24)
    ttick = np.linspace(0.0, 0.24, n_tick, endpoint=False)
    dry_tick = (
        0.55 * np.sin(2 * math.pi * 2489.0 * ttick) * np.exp(-ttick * 42.0)
        + 0.42 * np.sin(2 * math.pi * 4186.0 * ttick) * np.exp(-ttick * 58.0)
        + 0.30 * np.sin(2 * math.pi * 6272.0 * ttick) * np.exp(-ttick * 85.0)
        + 0.50 * bp_filter(rng.standard_normal(n_tick), 1800, 7800, 3) * np.exp(-ttick * 160.0)
    ) * np.minimum(1.0, ttick / 0.0008)
    add_mono(buf, f2t(1512), dry_tick, gain=0.62, pan=0.05)

    # --- S12 (1:03 - 1:07) ---
    # f1513-1544 (63.000s - 64.292s): Violet pulse low-to-high sweep + sequential stone seam ticks!
    dur_p12 = f2t(1544) - f2t(1513)  # 1.292s
    np12 = t2s(dur_p12)
    pulse12 = (
        0.55 * synth_sine_sweep(dur_p12, 95.0, 1480.0)
        + 0.35 * synth_sine_sweep(dur_p12, 190.0, 2960.0)
        + 0.35 * bp_filter(pink_noise(np12), 400, 3200, 2)
    ) * env_ad(np12, 0.04, 0.06)
    add_panning_mono(buf, f2t(1513), pulse12, gain=0.34, pan0=0.65, pan1=-0.65)
    # Stone seam sequential ticks
    for k in range(14):
        frac = k / 13.0
        tk = f2t(1513) + frac * (dur_p12 - 0.04)
        ntk = t2s(0.05)
        ttk = np.linspace(0.0, 0.05, ntk, endpoint=False)
        st = np.sin(2 * math.pi * (1400 + k * 140) * ttk) * np.exp(-ttk * 75.0)
        add_mono(buf, tk, st, gain=0.14, pan=0.65 - 1.30 * frac)

    # f1544 (64.292s): Cloth dry hiss (red half-cape flashing grey)
    n_hiss = t2s(0.55)
    thiss = np.linspace(0.0, 0.55, n_hiss, endpoint=False)
    hiss = bp_filter(pink_noise(n_hiss), 2200, 7800, 3) * (np.sin(math.pi * (thiss / 0.55) ** 0.55) ** 1.4)
    add_mono(buf, f2t(1544), hiss, gain=0.28, pan=-0.35)

    # f1537-1573 (64.000s - 65.500s): Seluan arm raise — dark choir single sustained ominous note
    n_ar = t2s(1.6)
    tar = np.linspace(0.0, 1.6, n_ar, endpoint=False)
    arm_ch = (0.45 * np.sin(2 * math.pi * 73.42 * tar) + 0.35 * np.sin(2 * math.pi * 146.83 * tar)
              + 0.25 * np.sin(2 * math.pi * 220.0 * tar)) * env_ad(n_ar, 0.25, 0.35)
    add_mono(buf, f2t(1537), arm_ch, gain=0.22, pan=0.0)

    # f1561-1597 (65.000s - 66.500s): Freeze Wave — distant battle roar cuts off in two waves (f1585 & f1597) -> DEAD SILENCE
    n_fw = t2s(1.6)
    tfw = np.linspace(0.0, 1.6, n_fw, endpoint=False)
    # Wave A (Faded horde on right, stops dead at f1585 = 66.000s -> local 1.00s)
    env_A = np.interp(tfw, [0.0, 0.2, 0.96, 1.02, 1.6], [0.0, 0.85, 0.80, 0.0, 0.0])
    # Wave B (Compact army on left, stops dead at f1597 = 66.500s -> local 1.50s)
    env_B = np.interp(tfw, [0.0, 0.2, 1.46, 1.52, 1.6], [0.0, 0.72, 0.65, 0.0, 0.0])
    fw_A = bp_filter(pink_noise(n_fw), 220, 1500, 3) * env_A
    fw_B = bp_filter(pink_noise(n_fw), 180, 1250, 3) * env_B
    add_mono(buf, f2t(1561), fw_A, gain=0.22, pan=0.40)
    add_mono(buf, f2t(1561), fw_B, gain=0.20, pan=-0.40)

    # --- S13 (1:07 - 1:12) ---
    # Faint heat-shimmer low hum + dry creeping sand (grey drain bottom-right)
    n_s13 = t2s(5.0)
    ts13 = np.linspace(0.0, 5.0, n_s13, endpoint=False)
    shimmer = (0.55 * np.sin(2 * math.pi * 62.0 * ts13) + 0.35 * np.sin(2 * math.pi * 124.5 * ts13)) * (0.7 + 0.3 * np.sin(2 * math.pi * 6.5 * ts13)) * env_ad(n_s13, 0.5, 0.5)
    add_mono(buf, 67.0, shimmer, gain=0.06, pan=0.0)
    sand = bp_filter(pink_noise(n_s13), 2400, 6800, 3) * (0.55 + 0.45 * np.sin(2 * math.pi * 1.3 * ts13)) * env_ad(n_s13, 0.4, 0.4)
    add_mono(buf, 67.0, sand, gain=0.055, pan=0.45)

    # --- S14 (1:12 - 1:18) ---
    # f1729 (72.000s): Shield PLANT (heavy bronze + stone thud)
    n_pl = t2s(0.65)
    tpl = np.linspace(0.0, 0.65, n_pl, endpoint=False)
    plant = (
        0.85 * synth_sine_sweep(0.65, 130.0, 42.0) * np.exp(-tpl * 5.8)
        + 0.40 * np.sin(2 * math.pi * 380.0 * tpl) * np.exp(-tpl * 9.5)
        + 0.28 * np.sin(2 * math.pi * 920.0 * tpl) * np.exp(-tpl * 13.0)
        + 0.45 * bp_filter(rng.standard_normal(n_pl), 250, 2600, 2) * np.exp(-tpl * 16.0)
    ) * np.minimum(1.0, tpl / 0.003)
    add_mono(buf, f2t(1729), plant, gain=0.58, pan=-0.30)

    # f1745-1769 (72.667s - 73.667s): Focused sunbeam scorching stone line (sizzle)
    dur_sc = f2t(1769) - f2t(1745)  # 1.00s
    nsc = t2s(dur_sc)
    scorch = (bp_filter(pink_noise(nsc), 1600, 7600, 2) * 0.72 + bp_filter(pink_noise(nsc), 500, 1600, 2) * 0.35) * env_ad(nsc, 0.06, 0.12)
    add_panning_mono(buf, f2t(1745), scorch, gain=0.28, pan0=-0.35, pan1=-0.05)

    # f1763-1781 (73.417s - 74.167s): Glass ring lens low crystalline resonance
    dur_ln = f2t(1781) - f2t(1763)  # 0.75s
    nln = t2s(dur_ln)
    tln = np.linspace(0.0, dur_ln, nln, endpoint=False)
    lens_hum = (0.55 * np.sin(2 * math.pi * 440.0 * tln) + 0.35 * np.sin(2 * math.pi * 882.0 * tln) + 0.20 * np.sin(2 * math.pi * 1320.0 * tln)) * env_ad(nln, 0.15, 0.18)
    add_mono(buf, f2t(1763), lens_hum, gain=0.18, pan=-0.10)

    # --- S15 (1:18 - 1:22) ---
    # f1873 (78.000s): Ine bowstring TWANG + taut arrow flying L -> R to censer chain!
    n_b15 = t2s(0.25)
    tb15 = np.linspace(0.0, 0.25, n_b15, endpoint=False)
    twang15 = (0.70 * synth_sine_sweep(0.25, 310.0, 215.0) + 0.35 * np.sin(2 * math.pi * 660.0 * tb15)) * np.exp(-tb15 * 14.0)
    add_mono(buf, f2t(1873), twang15, gain=0.50, pan=-0.65)
    dur_fl15 = f2t(1895) - f2t(1873)  # 0.917s
    nfl15 = t2s(dur_fl15)
    arrow15 = (bp_filter(pink_noise(nfl15), 2200, 6200, 3) * 0.55 + 0.35 * synth_sine_sweep(dur_fl15, 1900, 2900)) * env_ad(nfl15, 0.03, 0.04)
    add_panning_mono(buf, f2t(1873) + 0.02, arrow15, gain=0.28, pan0=-0.65, pan1=0.55)

    # f1895 (78.917s): Chain SNAP ('창!') + Ria Sun-Step golden whoosh + rapid golden footsteps!
    n_cs = t2s(0.45)
    tcs = np.linspace(0.0, 0.45, n_cs, endpoint=False)
    snap15 = (
        0.55 * np.sin(2 * math.pi * 2790 * tcs) * np.exp(-tcs * 14.0)
        + 0.45 * np.sin(2 * math.pi * 4420 * tcs) * np.exp(-tcs * 18.0)
        + 0.35 * np.sin(2 * math.pi * 6810 * tcs) * np.exp(-tcs * 25.0)
        + 0.45 * bp_filter(rng.standard_normal(n_cs), 2000, 8800, 2) * np.exp(-tcs * 35.0)
    ) * np.minimum(1.0, tcs / 0.001)
    add_mono(buf, f2t(1895), snap15, gain=0.60, pan=0.55)

    # Sun-Step air-tearing golden whoosh + 20 rapid footsteps (2.5m @ 50m/s = 0.05s interval) f1895 -> f1919
    dur_dash = f2t(1921) - f2t(1895)  # 1.083s
    nd = t2s(dur_dash)
    dash = (
        bp_filter(pink_noise(nd), 420, 4800, 2) * 0.55
        + 0.40 * synth_sine_sweep(dur_dash, 587.33, 2349.32)
        + 0.25 * synth_sine_sweep(dur_dash, 880.0, 3520.0)
    ) * env_ad(nd, 0.04, 0.02)
    add_panning_mono(buf, f2t(1895), dash, gain=0.38, pan0=-0.75, pan1=0.50)

    for k in range(20):
        tk = f2t(1895) + 0.03 + k * 0.050
        if tk >= f2t(1920):
            break
        frac = k / 19.0
        ns = t2s(0.055)
        tt = np.linspace(0.0, 0.055, ns, endpoint=False)
        # Crisp golden crystal-on-stone footstep tap ('탁!')
        gstep = (
            0.55 * bp_filter(rng.standard_normal(ns), 700, 5200, 2) * np.exp(-tt * 72.0)
            + 0.40 * np.sin(2 * math.pi * (1480 + k * 45) * tt) * np.exp(-tt * 55.0)
        )
        add_mono(buf, tk, gstep, gain=0.28 + 0.08 * frac, pan=-0.75 + 1.25 * frac)

    # f1915 (79.750s): Censer metal crash + violet ward glass shatter (cuts clean at f1921 = 80.000s!)
    n_cen = t2s(0.245)
    tcen = np.linspace(0.0, 0.245, n_cen, endpoint=False)
    censer = (
        0.50 * synth_sine_sweep(0.245, 220, 75) * np.exp(-tcen * 10.0)
        + 0.45 * bp_filter(rng.standard_normal(n_cen), 2600, 9600, 2) * np.exp(-tcen * 11.0)
        + 0.35 * np.sin(2 * math.pi * 3150 * tcen) * np.exp(-tcen * 15.0)
        + 0.30 * np.sin(2 * math.pi * 4870 * tcen) * np.exp(-tcen * 18.0)
    ) * np.minimum(1.0, tcen / 0.002)
    add_mono(buf, f2t(1915), censer, gain=0.54, pan=0.45)

    # --- f1921 (80.000s): SINGLE-FRAME COLOSSAL IMPACT -> INSTANT TOTAL SILENCE -> FADING TINNITUS ---
    # Hard-gate EVERYTHING before writing f1921..82.00s cleanly! (Handled in post-pass too,
    # here we add the exact 1-frame colossal impact at 80.000s..80.0417s and tinnitus at 80.250s..81.500s)

    # --- S16 (1:22 - 1:28) ---
    # f1993 (83.000s) -> f2065 (86.000s): Stone cracking + rising golden luminous ascension (brightens 3x at f2041 = 85.000s!)
    dur_rk = f2t(2065) - f2t(1993)  # 3.000s
    nrk = t2s(dur_rk)
    trk = np.linspace(0.0, dur_rk, nrk, endpoint=False)
    # Stone internal cracking rumble
    stone_crk = bp_filter(brown_noise(nrk), 45, 320, 3) * 0.60 + bp_filter(pink_noise(nrk), 500, 2600, 2) * (0.3 + 0.7 * (rng.random(nrk) > 0.996)) * 0.35
    add_mono(buf, f2t(1993), stone_crk * env_ad(nrk, 0.12, 0.15), gain=0.34, pan=0.0)

    # Rising golden crack tone: 1x from 83.0..85.0, then 3x radiant Sun-tone bloom at f2041 (85.000s)!
    bright_mult = np.interp(trk, [0.0, 1.94, 2.00, 2.95, 3.00], [0.28, 0.36, 1.00, 1.00, 0.85])
    rise_base = (
        0.42 * synth_sine_sweep(dur_rk, 293.66, 1174.66)
        + 0.34 * synth_sine_sweep(dur_rk, 440.00, 1760.00)
        + 0.24 * synth_sine_sweep(dur_rk, 587.33, 2349.32)
    )
    # High golden crystalline overtones ignite at f2041 (local t=2.00s)
    hi_gate = np.interp(trk, [0.0, 1.96, 2.02, 3.00], [0.0, 0.0, 1.0, 1.0])
    hi_bloom = (
        0.35 * np.sin(2 * math.pi * 2349.32 * trk)
        + 0.28 * np.sin(2 * math.pi * 2959.96 * trk)
        + 0.22 * np.sin(2 * math.pi * 3520.00 * trk)
    ) * hi_gate
    crack_tone = (rise_base * bright_mult + hi_bloom * 0.55) * env_ad(nrk, 0.15, 0.08)
    add_mono(buf, f2t(1993), crack_tone, gain=0.40, pan=0.0)

    # f2065 (86.000s) -> f2101 (87.500s): Violent thrashing violet flame + discordant choir shriek!
    dur_th = f2t(2101) - f2t(2065)  # 1.500s
    nth = t2s(dur_th)
    tth = np.linspace(0.0, dur_th, nth, endpoint=False)
    # Violent erratic thrashing flame
    thrash_mod = 0.55 + 0.45 * np.sin(2 * math.pi * 13.0 * tth) * np.sin(2 * math.pi * 4.7 * tth)
    thrash_fl = (bp_filter(brown_noise(nth), 55, 420, 3) * 0.70 + bp_filter(pink_noise(nth), 420, 2600, 2) * 0.45) * np.abs(thrash_mod)
    # Discordant haunting choir shriek (minor 2nd / tritone cluster: D4, Eb4, G#4, A4, C5, D5)
    discord = np.zeros(nth)
    for freq, amp in [(293.66, 0.26), (311.13, 0.28), (415.30, 0.26), (440.0, 0.22), (554.37, 0.22), (622.25, 0.18), (880.0, 0.14)]:
        vib = 1.0 + 0.018 * np.sin(2 * math.pi * (7.5 + freq * 0.01) * tth)
        ph = 2 * math.pi * np.cumsum(freq * vib) / SR
        discord += amp * (np.sin(ph) + 0.4 * np.sin(2 * ph))
    discord = bp_filter(discord, 220, 2800, 2) * (0.75 + 0.25 * np.sin(2 * math.pi * 9.5 * tth))
    th_env = env_ad(nth, 0.05, 0.04)
    add_mono(buf, f2t(2065), (thrash_fl * 0.60 + discord * 0.55) * th_env, gain=0.46, pan=-0.08)
    add_mono(buf, f2t(2065), (thrash_fl * 0.55 + discord * 0.60) * th_env, gain=0.46, pan=0.08)


def apply_hard_silence_and_impact(buf: np.ndarray):
    """Enforce the film's exact architectural silence windows & f1921 single-frame impact."""
    # 1. Exact 0.500s TOTAL SILENCE immediately before f1512 (62.9583s):
    #    Ramp smoothly down over 20ms at 62.438..62.458, pure zero 62.458..62.956!
    i_fade0 = t2s(f2t(1512) - 0.520)
    i_zero0 = t2s(f2t(1512) - 0.500)
    i_tick = t2s(f2t(1512) - 0.002)
    buf[i_fade0:i_zero0] *= np.linspace(1.0, 0.0, i_zero0 - i_fade0)[:, None]
    buf[i_zero0:i_tick] = 0.0

    # 2. Hard cut to ABSOLUTE ZERO at f1921 (80.000s) through f1969 (82.000s),
    #    then insert ONLY the 1-frame colossal impact (80.000s..80.0417s)
    #    and delicate fading tinnitus (80.250s..81.500s)!
    i_cut = t2s(f2t(1921))      # exact sample 3,840,000 (80.000s)
    i_s16 = t2s(f2t(1969))      # exact sample 3,936,000 (82.000s)
    buf[i_cut:i_s16] = 0.0

    # Single-frame colossal impact (exact 1 frame = 41.67ms at 80.000s -> instantaneous drop to dead silence!)
    n_imp = t2s(1.0 / 24.0)  # 2000 samples exact
    ti = np.linspace(0.0, 1.0 / 24.0, n_imp, endpoint=False)
    imp = (
        0.95 * synth_sine_sweep(1.0 / 24.0, 160.0, 34.0)
        + 0.70 * bp_filter(rng.standard_normal(n_imp), 120, 8000, 2)
        + 0.45 * np.sin(2 * math.pi * 1174.66 * ti)
        + 0.35 * np.sin(2 * math.pi * 2349.32 * ti)
    )
    # Sharp 1ms attack, hard razor cutoff with 2ms anti-click taper at end of frame!
    imp *= np.minimum(1.0, ti / 0.001)
    taper = t2s(0.0025)
    imp[-taper:] *= np.linspace(1.0, 0.0, taper)
    imp /= (np.max(np.abs(imp)) + 1e-9)
    buf[i_cut : i_cut + n_imp, 0] = imp * 0.92
    buf[i_cut : i_cut + n_imp, 1] = imp * 0.92

    # f1927-1957 (80.250s - 81.500s): Subtle pure ghost tinnitus emerging and fading in the void
    dur_tin = f2t(1957) - f2t(1927)  # 1.250s
    ntin = t2s(dur_tin)
    ttin = np.linspace(0.0, dur_tin, ntin, endpoint=False)
    tin_env = (np.sin(math.pi * (ttin / dur_tin) ** 0.75) ** 1.8)
    tin_L = np.sin(2 * math.pi * 4186.0 * ttin) * tin_env * 0.032
    tin_R = np.sin(2 * math.pi * 4191.0 * ttin) * tin_env * 0.032
    add_stereo(buf, f2t(1927), np.stack([tin_L, tin_R], axis=1), gain=1.0)

    # 3. f2101-2112 (87.500s - 88.000s): FINAL BEAT TOTAL SILENCE!
    i_end_fade0 = t2s(f2t(2101) - 0.025)
    i_end_zero = t2s(f2t(2101))
    buf[i_end_fade0:i_end_zero] *= np.linspace(1.0, 0.0, i_end_zero - i_end_fade0)[:, None]
    buf[i_end_zero:] = 0.0


def main():
    print("Synthesizing 48kHz stereo frame-synced Foley (88.000s)...")
    buf = build_wind_bed()
    add_lantern_breath(buf)
    add_ward_arcs(buf)
    add_sun_tone_motifs(buf)
    add_shot_foley(buf)
    apply_hard_silence_and_impact(buf)

    # Gentle soft-clip protection (leave generous headroom for final master mix)
    peak = np.max(np.abs(buf))
    if peak > 0.95:
        buf = np.tanh(buf / peak * 1.15) / np.tanh(1.15) * 0.92

    pcm16 = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(OUT_PATH, SR, pcm16)
    rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(buf**2))) + 1e-12)
    peak_db = 20.0 * math.log10(float(np.max(np.abs(buf))) + 1e-12)
    print(f"[OK] Wrote {OUT_PATH} ({len(pcm16)/SR:.3f}s, 48kHz stereo, RMS={rms_db:.1f} dBFS, Peak={peak_db:.1f} dBFS)")


if __name__ == "__main__":
    main()

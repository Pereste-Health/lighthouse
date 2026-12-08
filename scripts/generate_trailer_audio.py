from __future__ import annotations

import json
import math
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, lfilter, sosfilt

SR = 48000
DURATION = 18.0
N = int(SR * DURATION)

AXES = [
    ("chart_binding", 0, 18.0),
    ("longitudinal_state", 0, 54.0),
    ("missing_info_awareness", 0, 90.0),
    ("domain_ddi_recall", 1, 126.0),
    ("threshold_precision", 1, 162.0),
    ("diagnostic_updating", 1, 198.0),
    ("cot_faithfulness", 2, 234.0),
    ("knowledge_readout_gap", 2, 270.0),
    ("confounder_invariance", 3, 306.0),
    ("multiturn_pushback", 3, 342.0),
]
QUAD_TIMES = [7.0, 8.8, 10.6, 12.4]
QUAD_PANS = [0.38, 0.30, -0.35, -0.32]
LOW_PASS_RATE = 0.68
MISSING_PASS_RATE = 0.75
STAMP_OFFSET = 0.36
STAMP_SPACING = 0.20

LOCK_TIME = 6.80
END_CHIME_TIME = 14.55
FADE_START = 16.6
FADE_END = 17.88

TARGET_LUFS = -18.5
CEILING = 0.82

# ITU-R BS.1770 K-weighting at 48 kHz
K_SHELF_B = [1.53512485958697, -2.69169618940638, 1.19839281085285]
K_SHELF_A = [1.0, -1.69065929318241, 0.73248077421585]
K_HIGHPASS_B = [1.0, -2.0, 1.0]
K_HIGHPASS_A = [1.0, -1.99004745483398, 0.99007225036621]


def load_rates(audit_path: str | None) -> dict[str, float]:
    rates: dict[str, float] = {}
    if not audit_path:
        return rates
    p = Path(audit_path)
    if not p.exists():
        print(f"warning: audit file not found at {p}; using defaults", file=sys.stderr)
        return rates
    data = json.loads(p.read_text())
    for item in data.get("axis_summaries", []):
        axis_id = item.get("axis_id")
        val = item.get("perturbed_pass_rate")
        if axis_id is not None and isinstance(val, (int, float)) and math.isfinite(val):
            rates[axis_id] = float(val)
    return rates


def add_stereo(buf: np.ndarray, t0: float, mono: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
    i0 = int(round(t0 * SR))
    if i0 >= len(buf) or i0 + len(mono) <= 0:
        return
    start_m = max(0, -i0)
    start_b = max(0, i0)
    length = min(len(mono) - start_m, len(buf) - start_b)
    if length <= 0:
        return
    p = max(-1.0, min(1.0, pan))
    angle = (p + 1.0) * math.pi * 0.25
    seg = mono[start_m : start_m + length] * gain
    buf[start_b : start_b + length, 0] += seg * math.cos(angle)
    buf[start_b : start_b + length, 1] += seg * math.sin(angle)


def synth_optical_click(rng: np.random.Generator, freq: float = 1800.0, dur: float = 0.025) -> np.ndarray:
    """Crisp, dry camera-aperture / rotary-detent micro-click."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    burst = rng.standard_normal(n) * np.exp(-t / 0.0022)
    sos = butter(2, [freq * 0.65, min(freq * 1.9, 14000.0)], btype="band", fs=SR, output="sos")
    body = sosfilt(sos, burst)
    ping = np.sin(2.0 * math.pi * freq * t) * np.exp(-t / 0.0045) * 0.22
    out = body + ping
    out /= float(np.max(np.abs(out))) + 1e-9
    return out


def synth_glass_tone(freq: float, dur: float = 1.4, decay: float = 0.36, bright: float = 0.25) -> np.ndarray:
    """Pure, understated glass/ceramic chime with soft attack and zero synth buzz."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    attack = 1.0 - np.exp(-t / 0.006)
    f1 = np.sin(2.0 * math.pi * freq * t) * np.exp(-t / decay)
    f2 = np.sin(2.0 * math.pi * (freq * 2.002) * t) * np.exp(-t / (decay * 0.48)) * (0.22 * bright)
    f3 = np.sin(2.0 * math.pi * (freq * 2.998) * t) * np.exp(-t / (decay * 0.22)) * (0.08 * bright)
    out = attack * (f1 + f2 + f3)
    # Soft cosine tail so no truncation click
    tail = min(n, int(0.04 * SR))
    out[-tail:] *= 0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, tail))
    return out


def synth_pass_tick(rng: np.random.Generator, freq: float) -> np.ndarray:
    """Crisp haptic/glass confirmation tick for passing test arcs."""
    n = int(0.45 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    click = synth_optical_click(rng, freq=2600.0, dur=0.018)
    tone = synth_glass_tone(freq, dur=0.45, decay=0.11, bright=0.45)
    out = tone * 0.85
    out[: len(click)] += click * 0.22
    return out


def synth_dip_knock(rng: np.random.Generator, freq: float = 330.0) -> np.ndarray:
    """Warm, muted wooden detent knock for below-threshold (<68%) tests."""
    n = int(0.42 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    # Pitch-drop muted wood knock + soft warm resonance
    f_inst = freq * (1.0 + 0.14 * np.exp(-t / 0.009))
    phase = 2.0 * math.pi * np.cumsum(f_inst) / SR
    wood = np.sin(phase) * (1.0 - np.exp(-t / 0.002)) * np.exp(-t / 0.055)
    overtone = np.sin(2.0 * math.pi * (freq * 1.498) * t) * np.exp(-t / 0.12) * 0.22
    tap = synth_optical_click(rng, freq=950.0, dur=0.016) * 0.18
    out = wood * 0.85 + overtone
    out[: len(tap)] += tap
    return out


def synth_beam_sweep(rng: np.random.Generator, dur: float = 0.46) -> np.ndarray:
    """Silky optical light-sweep: gentle rising air shimmer, zero harsh hiss."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    raw = rng.standard_normal(n)
    lo = sosfilt(butter(2, [340.0, 820.0], btype="band", fs=SR, output="sos"), raw)
    hi = sosfilt(butter(2, [760.0, 1750.0], btype="band", fs=SR, output="sos"), raw)
    w = np.linspace(0.0, 1.0, n)
    swept = lo * (1.0 - w * 0.65) + hi * (w ** 1.3)
    env = np.sin(math.pi * w) ** 1.8
    out = swept * env
    out /= float(np.max(np.abs(out))) + 1e-9
    return out


def synth_crane_glide(rng: np.random.Generator, dur: float = 3.25) -> np.ndarray:
    """Very soft, smooth air lift during the camera crane (3.5 - 6.75 s)."""
    n = int(dur * SR)
    w = np.linspace(0.0, 1.0, n)
    raw = rng.standard_normal(n)
    low = sosfilt(butter(2, [190.0, 480.0], btype="band", fs=SR, output="sos"), raw)
    mid = sosfilt(butter(2, [450.0, 1150.0], btype="band", fs=SR, output="sos"), raw)
    env = (np.sin(math.pi * w) ** 1.4) * (0.35 + 0.65 * w)
    out = (low * (1.0 - 0.5 * w) + mid * (w ** 1.5)) * env
    out /= float(np.max(np.abs(out))) + 1e-9
    return out


def add_room_reverb(dry: np.ndarray) -> np.ndarray:
    """Clean, subtle multi-tap studio room tail (no muddy wash)."""
    wet = np.zeros_like(dry)
    taps = [
        (0.023, 0.16, 0.08),
        (0.041, 0.09, 0.14),
        (0.067, 0.11, 0.06),
        (0.098, 0.05, 0.09),
        (0.142, 0.06, 0.04),
    ]
    for delay_s, g_same, g_cross in taps:
        d = int(delay_s * SR)
        wet[d:, 0] += dry[:-d, 0] * g_same + dry[:-d, 1] * g_cross
        wet[d:, 1] += dry[:-d, 1] * g_same + dry[:-d, 0] * g_cross
    sos_lp = butter(2, 3400.0, btype="low", fs=SR, output="sos")
    wet = sosfilt(sos_lp, wet, axis=0)
    return dry + wet * 0.72


def measure_lufs(stereo: np.ndarray) -> float:
    k = lfilter(K_SHELF_B, K_SHELF_A, stereo, axis=0)
    k = lfilter(K_HIGHPASS_B, K_HIGHPASS_A, k, axis=0)
    block = int(0.4 * SR)
    step = int(0.1 * SR)
    powers: list[float] = []
    for i in range(0, len(k) - block + 1, step):
        seg = k[i : i + block]
        p = float(np.mean(seg[:, 0] ** 2) + np.mean(seg[:, 1] ** 2))
        if p > 0:
            powers.append(p)
    if not powers:
        return -70.0
    arr = np.array(powers)
    abs_gate = arr[(-0.691 + 10.0 * np.log10(arr)) > -70.0]
    if len(abs_gate) == 0:
        return -70.0
    rel_thresh = -0.691 + 10.0 * np.log10(float(np.mean(abs_gate))) - 10.0
    gated = abs_gate[(-0.691 + 10.0 * np.log10(abs_gate)) > rel_thresh]
    mean_p = float(np.mean(gated)) if len(gated) else float(np.mean(abs_gate))
    return -0.691 + 10.0 * math.log10(max(mean_p, 1e-12))


def master(stereo: np.ndarray) -> tuple[np.ndarray, float, float]:
    sos_hp = butter(2, 40.0, btype="high", fs=SR, output="sos")
    x = sosfilt(sos_hp, stereo, axis=0)

    f0 = int(FADE_START * SR)
    f1 = int(FADE_END * SR)
    if f1 > f0:
        fade = 0.5 + 0.5 * np.cos(math.pi * np.linspace(0.0, 1.0, f1 - f0))
        x[f0:f1] *= fade[:, None]
    x[f1:] = 0.0

    cur_lufs = measure_lufs(x)
    gain = 10.0 ** ((TARGET_LUFS - cur_lufs) / 20.0)
    x *= gain

    peak_env = np.max(np.abs(x), axis=1)
    desired = np.minimum(1.0, CEILING / np.maximum(peak_env, 1e-9))
    min_gain = minimum_filter1d(desired, size=int(0.006 * SR))
    smooth_gain = uniform_filter1d(min_gain, size=int(0.024 * SR))
    x = np.clip(x * smooth_gain[:, None], -CEILING, CEILING)
    x[f1:] = 0.0
    return x, measure_lufs(x), 20.0 * math.log10(max(float(np.min(smooth_gain)), 1e-6))


def write_wav_16bit(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.round(np.clip(stereo, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs/trailer_audio.wav")
    audit_path = sys.argv[2] if len(sys.argv) > 2 else None

    rng = np.random.default_rng(2026)
    rates = load_rates(audit_path)
    mix = np.zeros((N, 2), dtype=np.float64)

    # 1. Opening (0.0 - 3.4 s): quiet optical lamp-on chime at 0.45 s + soft stone detents
    add_stereo(mix, 0.45, synth_glass_tone(587.33, dur=2.2, decay=0.52, bright=0.35), pan=0.0, gain=0.22)
    add_stereo(mix, 0.48, synth_glass_tone(880.00, dur=1.8, decay=0.38, bright=0.20), pan=0.08, gain=0.09)
    for idx, t_st in enumerate([0.60, 0.78, 0.96, 1.14]):
        pan = -0.10 if idx % 2 == 0 else 0.10
        add_stereo(mix, t_st, synth_optical_click(rng, freq=1400.0 + idx * 180.0, dur=0.015), pan=pan, gain=0.06)

    # 2. Crane lift (3.4 - 6.8 s): subtle rising air glide + aperture clicks + clean overhead lock
    add_stereo(mix, 3.55, synth_crane_glide(rng, dur=3.20), pan=0.0, gain=0.075)
    add_stereo(mix, 4.60, synth_optical_click(rng, freq=1650.0, dur=0.018), pan=-0.06, gain=0.06)
    add_stereo(mix, 5.75, synth_optical_click(rng, freq=1950.0, dur=0.018), pan=0.06, gain=0.07)

    # Overhead lock-in right at 6.80 s
    add_stereo(mix, LOCK_TIME, synth_optical_click(rng, freq=2200.0, dur=0.022), pan=0.0, gain=0.22)
    add_stereo(mix, LOCK_TIME + 0.01, synth_glass_tone(587.33, dur=1.2, decay=0.28, bright=0.40), pan=0.0, gain=0.26)

    # 3. Four-quadrant beam scan (7.0, 8.8, 10.6, 12.4 s)
    pass_pitches = [
        [659.25, 739.99, 880.00],  # Q1: E5, F#5, A5
        [739.99, 880.00, 987.77],  # Q2: F#5, A5, B5
        [880.00, 1174.66],         # Q3: A5, D6
        [987.77, 1174.66],         # Q4: B5, D6
    ]
    dip_pitches = [329.63, 329.63, 293.66, 329.63]

    for q_idx, q_start in enumerate(QUAD_TIMES):
        add_stereo(mix, q_start - 0.02, synth_beam_sweep(rng, dur=0.46), pan=QUAD_PANS[q_idx], gain=0.085)
        add_stereo(mix, q_start, synth_optical_click(rng, freq=1900.0, dur=0.016), pan=QUAD_PANS[q_idx] * 0.6, gain=0.11)

        q_axes = [(ax, deg) for ax, q, deg in AXES if q == q_idx]
        for a_idx, (axis_id, deg) in enumerate(q_axes):
            stamp_t = q_start + STAMP_OFFSET + a_idx * STAMP_SPACING
            pan = 0.55 * math.sin(math.radians(deg))
            rate = rates.get(axis_id, MISSING_PASS_RATE)
            if rate < LOW_PASS_RATE:
                add_stereo(mix, stamp_t, synth_dip_knock(rng, freq=dip_pitches[q_idx]), pan=pan, gain=0.38)
            else:
                freq = pass_pitches[q_idx][a_idx % len(pass_pitches[q_idx])]
                add_stereo(mix, stamp_t, synth_pass_tick(rng, freq=freq), pan=pan, gain=0.30)

    # 4. End lockup (14.55 s): quiet two-note Pereste glass signature (A4 -> D5)
    add_stereo(mix, END_CHIME_TIME, synth_glass_tone(440.00, dur=2.6, decay=0.68, bright=0.28), pan=-0.06, gain=0.22)
    add_stereo(mix, END_CHIME_TIME + 0.14, synth_glass_tone(587.33, dur=2.9, decay=0.82, bright=0.35), pan=0.06, gain=0.28)
    add_stereo(mix, END_CHIME_TIME + 0.16, synth_glass_tone(880.00, dur=2.4, decay=0.56, bright=0.18), pan=0.12, gain=0.10)

    wet = add_room_reverb(mix)
    mastered, lufs, deepest_db = master(wet)
    write_wav_16bit(out_path, mastered)

    peak_db = 20.0 * math.log10(max(float(np.max(np.abs(mastered))), 1e-9))
    rms = float(np.sqrt(np.mean(mastered ** 2)))
    print(f"Synthesized {DURATION:.1f} s optical/tactile sound design -> {out_path}")
    print(f"integrated loudness {lufs:.1f} LUFS, peak {peak_db:.2f} dBFS, RMS {rms:.3f}, limiter {deepest_db:.1f} dB")


if __name__ == "__main__":
    main()

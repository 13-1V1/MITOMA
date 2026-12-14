# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Small dubstep-flavoured effects for MITOMA's sound effects, on numpy float
# arrays shaped (frames, channels) at 44.1 kHz. Used by make_sfx.py.
#   wobble  - LFO-swept low-pass ("wub")
#   sub     - pitch-diving sine sub-bass layered underneath (the "drop")
#   growl   - drive + tanh saturation, then a band-pass bite
#   stutter - repeats the opening slice like a gated roll
#   crush   - bit + sample-rate reduction
import numpy as np

RATE = 44100


def wobble(x, rate_hz=4.0, low=180.0, high=2600.0, depth=1.0):
    """Low-pass whose cutoff sweeps between low and high at rate_hz."""
    n = len(x)
    t = np.arange(n) / RATE
    lfo = 0.5 - 0.5 * np.cos(2 * np.pi * rate_hz * t)          # 0..1
    cutoff = low * (high / low) ** (lfo * depth)
    a = 1 - np.exp(-2 * np.pi * cutoff / RATE)                  # one-pole coeff
    y = np.empty_like(x)
    state = np.zeros(x.shape[1], np.float32)
    for i in range(n):                                          # two poles = 12 dB/oct
        state = state + a[i] * (x[i] - state)
        y[i] = state
    state[:] = 0
    for i in range(n):
        state = state + a[i] * (y[i] - state)
        y[i] = state
    return y


def sub(x, start_hz=110.0, end_hz=32.0, seconds=0.6, level=0.5, drive=2.0):
    """Adds a sine sub-bass that dives from start_hz to end_hz."""
    n = min(len(x), int(seconds * RATE))
    t = np.arange(n) / RATE
    freq = end_hz + (start_hz - end_hz) * np.exp(-t * 6 / seconds)
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    env = np.minimum(1, t / 0.004) * np.exp(-t * 3 / seconds)
    tone = np.tanh(drive * np.sin(phase)) / np.tanh(drive) * env * level
    peak = np.abs(x).max() or 1.0
    y = x.copy()
    y[:n] += (tone * peak)[:, None]
    return y


def growl(x, drive=4.0, mix=0.6):
    """Saturates and keeps the gritty mids."""
    peak = np.abs(x).max() or 1.0
    d = np.tanh(drive * x / peak) * peak
    return x * (1 - mix) + d * mix


def stutter(x, slice_s=0.06, repeats=3):
    """Rolls the first slice a few times before the full sound plays."""
    n = int(slice_s * RATE)
    if len(x) < n * 2:
        return x
    piece = x[:n].copy()
    gate = np.ones(n, np.float32)
    gate[int(n * 0.7):] = np.linspace(1, 0, n - int(n * 0.7))
    piece *= gate[:, None]
    return np.concatenate([piece] * repeats + [x])


def crush(x, bits=6, hold=4, mix=0.5):
    """Bit and sample-rate reduction for a digital grit edge."""
    steps = 2 ** (bits - 1)
    y = np.round(x * steps) / steps
    y = np.repeat(y[::hold], hold, axis=0)[: len(x)]
    return x * (1 - mix) + y * mix


def apply(x, chain):
    """chain: list of (name, kwargs)."""
    for name, kwargs in chain:
        x = globals()[name](x, **kwargs).astype(np.float32)
    return x

"""Analysis helpers for processed GPR data: envelope, reflector picking, depth conversion, stats.
All functions take a 2D array (samples x traces) as returned by pipeline.process()."""
import csv
import numpy as np
from scipy.signal import hilbert
from scipy.ndimage import maximum_filter, uniform_filter1d


def envelope(data):
    """Instantaneous amplitude (Hilbert envelope) along the time axis."""
    return np.abs(hilbert(np.asarray(data, float), axis=0))


def twt_to_depth(twtt_ns, velocity=0.1):
    """Two-way travel time (ns) -> depth (m). velocity in m/ns (0.1 = typical dry soil)."""
    return np.asarray(twtt_ns, float) * float(velocity) / 2.0


def pick_reflectors(env, percentile=97.0, window=(15, 9), max_picks=500):
    """Pick strong local maxima of the envelope.
    Returns array of rows (sample_index, trace_index, normalised_amplitude 0..1), strongest first."""
    e = np.asarray(env, float)
    e = e / (np.percentile(e, 99.5) or 1.0)
    thr = np.percentile(e, percentile)
    is_peak = (e == maximum_filter(e, size=window)) & (e >= thr)
    s, t = np.nonzero(is_peak)
    a = np.clip(e[s, t], 0, 1)
    order = np.argsort(-a)[:max_picks]
    return np.c_[s[order], t[order], a[order]]


def picks_to_world(picks, twtt=None, pos=None, velocity=0.1):
    """Convert sample/trace indices to (distance_m, depth_m, amplitude). Without twtt/pos, indices are kept."""
    p = np.asarray(picks, float)
    if len(p) == 0:
        return p.reshape(0, 3)
    s, t = p[:, 0].astype(int), p[:, 1].astype(int)
    x = np.asarray(pos, float)[t] if pos is not None else t.astype(float)
    d = twt_to_depth(np.asarray(twtt, float)[s], velocity) if twtt is not None else s.astype(float)
    return np.c_[x, d, p[:, 2]]


def save_picks_csv(picks_world, path, units=('m', 'm')):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['distance_%s' % units[0], 'depth_%s' % units[1], 'amplitude'])
        for r in picks_world:
            w.writerow(['%.4f' % r[0], '%.4f' % r[1], '%.4f' % r[2]])
    return path


def amplitude_vs_depth(env, smooth=9):
    """Mean normalised envelope per sample (depth profile) - shows signal decay."""
    m = np.asarray(env, float).mean(1)
    m = m / (m.max() or 1.0)
    return uniform_filter1d(m, size=max(1, int(smooth)))


def summary(data, env=None):
    """Quick quality numbers for a processed profile."""
    a = np.asarray(data, float)
    env = envelope(a) if env is None else env
    prof = amplitude_vs_depth(env)
    half = np.nonzero(prof < 0.5)[0]
    tail = env[-max(5, a.shape[0] // 10):]
    noise = np.median(tail)                 # late-time envelope = noise floor estimate
    sig = np.percentile(env, 99)            # strong-reflection level
    return {
        'samples': int(a.shape[0]),
        'traces': int(a.shape[1]),
        'rms': float(np.sqrt(np.mean(a ** 2))),
        'snr_db': float(20 * np.log10((sig + 1e-12) / (noise + 1e-12))),
        'half_amplitude_sample': int(half[0]) if len(half) else None,
        'dynamic_range_db': float(20 * np.log10((np.percentile(env, 99.9) + 1e-12) / (np.percentile(env, 50) + 1e-12))),
    }

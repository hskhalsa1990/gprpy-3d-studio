"""Estimate radar velocity (m/ns) from diffraction hyperbolas by summing the envelope along
trial hyperbolas  t(x) = sqrt(t0^2 + (2(x-x0)/v)^2)  for each strong reflector pick."""
import numpy as np
import studio3d_analysis as analysis


def _score(env, tw, pos, s0, t0x, v, half_width):
    nt = env.shape[1]; x0 = pos[t0x]; t0 = tw[s0]
    lo, hi = max(0, t0x - half_width), min(nt, t0x + half_width + 1)
    x = pos[lo:hi]; t = np.sqrt(t0 ** 2 + (2 * (x - x0) / v) ** 2)
    si = np.interp(t, tw, np.arange(len(tw)), right=np.nan)
    ok = np.isfinite(si)
    if ok.sum() < 5: return 0.0
    vals = env[np.round(si[ok]).astype(int), np.arange(lo, hi)[ok]]
    return float(vals.mean())


def estimate(env, tw, pos, vmin=0.05, vmax=0.20, nv=31, max_picks=12, half_width=40, n_candidates=600):
    """Return (velocity m/ns, list of (v, score, distance_m, depth_m)). Needs twtt (ns) and positions (m).
    Every strong envelope point is tried as a hyperbola apex; the best ones (spatially separated) vote."""
    env = np.asarray(env, float); env = env / (np.percentile(env, 99.5) or 1)
    cand = analysis.pick_reflectors(env, percentile=90, window=(5, 3), max_picks=n_candidates)
    vs = np.linspace(vmin, vmax, nv); scored = []
    for s0, t0x, _ in cand.astype(int) if len(cand) else []:
        sc = np.array([_score(env, tw, pos, s0, t0x, v, half_width) for v in vs])
        k = int(np.argmax(sc)); flat = _score(env, tw, pos, s0, t0x, 50.0, half_width)
        if 0 < k < nv - 1 and sc[k] > 1.15 * flat:          # must beat a flat reflector to be a diffraction
            scored.append((sc[k] - flat, float(vs[k]), float(pos[t0x]), float(tw[s0]), int(s0), int(t0x)))
    scored.sort(reverse=True); keep = []
    for g, v, x, t, s0, t0x in scored:                       # non-maximum suppression
        if all(abs(t0x - k[5]) > half_width // 2 or abs(s0 - k[4]) > 20 for k in keep): keep.append((g, v, x, t, s0, t0x))
        if len(keep) >= max_picks: break
    res = [(v, g, x, t * v / 2) for g, v, x, t, _, _ in keep]
    if not res: return None, []
    w = np.array([r[1] for r in res]); v = np.array([r[0] for r in res])
    o = np.argsort(v); cw = np.cumsum(w[o]); med = float(v[o][np.searchsorted(cw, cw[-1] / 2)])
    return med, res

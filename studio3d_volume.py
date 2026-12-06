"""Build a 3D GPR volume (cube) from several profiles + their GPS tracks, and make a depth-slice sweep GIF.

usage:  python studio3d_volume.py A.DZT:A.xyz B.DZT:B.xyz [--out cube.npz] [--gif slices.gif] [--grid 60] [--migrate]
Each entry is  file[:gps[:dy]] ; gps = text/csv with x,y (,z) per line (interpolated along the traces);
dy = optional extra y shift. Without GPS, profile k is put on a parallel line y = k*spacing (relative units).
Output .npz: cube[z,y,x] (NaN = no data nearby), x, y, depth_idx.  Cube values are 0..1 normalised |amplitude|."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree

def read_gps(fn):
    rows = [r for r in (l.replace(',', ' ').replace(';', ' ').split() for l in open(fn)) if len(r) >= 2]
    g = []
    for r in rows:
        try: g.append([float(r[0]), float(r[1])])
        except ValueError: pass          # header / text lines
    return np.array(g)

def load_profile(spec, k, migrate=False):
    import studio3d_pipeline as pipeline
    parts = spec.split(':'); A = np.abs(pipeline.process(parts[0], migrate=migrate)); A = np.clip(A / np.percentile(A, 99), 0, 1)
    nt = A.shape[1]
    if len(parts) > 1 and parts[1]:
        g = read_gps(parts[1]); u = np.linspace(0, len(g) - 1, nt); i = np.arange(len(g))
        xy = np.c_[np.interp(u, i, g[:, 0]), np.interp(u, i, g[:, 1])]
    else:
        xy = np.c_[np.arange(nt, dtype=float), np.full(nt, k * nt * 0.12)]
    if len(parts) > 2: xy[:, 1] += float(parts[2])
    return A, xy

def build_cube(profiles, grid=60, nz=60, knn=8):
    ns = min(p[0].shape[0] for p in profiles); zi = np.linspace(0, ns - 1, nz).astype(int)
    pts = np.vstack([p[1] for p in profiles]); vals = np.hstack([p[0][zi][:, :] for p in profiles])   # nz x Ntot
    x0, y0 = pts.min(0); w, h = np.ptp(pts[:, 0]) or 1, np.ptp(pts[:, 1]) or 1
    X = np.linspace(x0, x0 + w, grid); Y = np.linspace(y0, y0 + h, grid); GX, GY = np.meshgrid(X, Y)
    d, idx = cKDTree(pts).query(np.c_[GX.ravel(), GY.ravel()], k=knn); R = max(w, h) / 6
    wt = 1.0 / (d ** 2 + (R * 0.1) ** 2); wt[d > R] = 0; sw = wt.sum(1)
    cube = (vals[:, idx] * wt[None]).sum(2) / np.where(sw == 0, np.nan, sw)[None]
    return cube.reshape(nz, grid, grid), X, Y, zi

def slice_gif(cube, path, cmap='turbo', frames=36):
    import io, matplotlib; matplotlib.use('Agg'); from matplotlib.figure import Figure; from PIL import Image
    fr = []
    for k in range(frames):
        z = int(k * (cube.shape[0] - 1) / (frames - 1)); f = Figure(figsize=(4.6, 4.2), dpi=90, facecolor='#0b0f19'); ax = f.add_subplot(111)
        ax.imshow(cube[z], origin='lower', cmap=cmap, vmin=0, vmax=1); ax.set_facecolor('#0b0f19'); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title('depth slice %d / %d' % (z + 1, cube.shape[0]), color='#e6edf7', fontsize=10)
        b = io.BytesIO(); f.savefig(b, format='png', facecolor='#0b0f19'); fr.append(Image.open(b).convert('RGB').quantize(128))
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=90, loop=0, optimize=True); return path

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('profiles', nargs='+'); a.add_argument('--out', default='cube.npz'); a.add_argument('--gif', default='')
    a.add_argument('--grid', type=int, default=60); a.add_argument('--migrate', action='store_true'); a = a.parse_args()
    P = [load_profile(s, k, a.migrate) for k, s in enumerate(a.profiles)]
    cube, X, Y, zi = build_cube(P, a.grid); np.savez_compressed(a.out, cube=cube, x=X, y=Y, depth_idx=zi)
    print('cube', cube.shape, 'coverage %.0f%%' % (100 * np.isfinite(cube[0]).mean()), '->', a.out)
    if a.gif: print('gif', slice_gif(cube, a.gif))

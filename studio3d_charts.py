"""24 kinds of 3D charts / graphs / diagrams drawn from real GPR data, each with epic colour themes.
Every chart function is  fn(ax, D, th)  where D = data dict from make_data() and th = a theme from themes.THEMES."""
import numpy as np
from matplotlib.collections import PolyCollection, LineCollection
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection
from matplotlib.colors import LightSource, Normalize
from scipy.ndimage import zoom, gaussian_filter


# ---------------------------------------------------------------- data
def _norm(a):
    a = np.abs(np.asarray(a, float)); return np.clip(a / (np.percentile(a, 99) or 1.0), 0, 1)


def _resample(a, ns, nt):
    return zoom(np.asarray(a, float), (ns / a.shape[0], nt / a.shape[1]), order=1)


def make_data(profile, second=None, third=None, gps=None):
    """profile/second/third: 2D processed arrays (samples x traces). gps: (n,2|3) track or None."""
    A = _norm(profile); B2 = _norm(second if second is not None else profile); C3 = _norm(third if third is not None else profile)
    S = _resample(gaussian_filter(A, 1.2), 50, 100); C = _resample(gaussian_filter(B2, 1.2), 40, 80); W = _resample(gaussian_filter(C3, 1.2), 40, 60)
    S, C, W = [np.clip(x / (x.max() or 1), 0, 1) for x in (S, C, W)]
    h, w = S[:48, :96].shape; B = S[:48, :96].reshape(8, h // 8, 16, w // 16).mean((1, 3)); B = B / (B.max() or 1)
    if gps is None:
        t = np.linspace(0, 4 * np.pi, 120); gps = np.c_[20 * np.cos(t) * (1 + t / 12), 20 * np.sin(t) * (1 + t / 12), t * 2]
    g = np.asarray(gps, float); g = g - g.min(0)
    if g.shape[1] == 2: g = np.c_[g, np.linspace(0, 1, len(g))]
    g = g[np.linspace(0, len(g) - 1, min(len(g), 120)).astype(int)]
    nz, ny, nx = 24, 14, 32                                          # pseudo-3D cube: profile extruded with falloff
    P = _resample(C, nz, nx); y = np.linspace(-1, 1, ny)
    ripple = 1 + 0.35 * np.sin(np.linspace(0, 5, nx))[None, :] * y[:, None]
    cube = np.clip(P[:, None, :] * np.exp(-(y[None, :, None] ** 2) * 1.6) * ripple[None], 0, 1)
    return dict(S=S, C=C, W=W, B=B, gps=g, cube=cube)


# ---------------------------------------------------------------- helpers
def _grid(Z):
    return np.meshgrid(np.arange(Z.shape[1]), np.arange(Z.shape[0]))


def _depth_axes(ax, th, labels=('distance', 'depth', 'amplitude')):
    ax.set_xlabel(labels[0], color=th['fg'], fontsize=7); ax.set_ylabel(labels[1], color=th['fg'], fontsize=7); ax.set_zlabel(labels[2], color=th['fg'], fontsize=7)


def _cm(th): return th['cmap']


# ---------------------------------------------------------------- 24 charts
def surface(ax, D, th):
    X, Y = _grid(D['S']); ax.plot_surface(X, Y, D['S'], cmap=_cm(th), linewidth=0, antialiased=True, rstride=1, cstride=1); ax.invert_yaxis(); ax.set_zlim(0, 1.3); _depth_axes(ax, th)

def wireframe(ax, D, th):
    X, Y = _grid(D['C']); ax.plot_wireframe(X, Y, D['C'], rstride=2, cstride=2, color=th['acc'][0], linewidth=.5); ax.invert_yaxis(); _depth_axes(ax, th)

def contour3d(ax, D, th):
    X, Y = _grid(D['C']); ax.contour3D(X, Y, D['C'], 34, cmap=_cm(th), linewidths=.9); ax.invert_yaxis(); _depth_axes(ax, th)

def contour_floor(ax, D, th):
    X, Y = _grid(D['S']); ax.plot_surface(X, Y, D['S'], cmap=_cm(th), alpha=.75, linewidth=0, rstride=2, cstride=2)
    ax.contourf(X, Y, D['S'], 18, zdir='z', offset=-.25, cmap=_cm(th)); ax.set_zlim(-.25, 1.3); ax.invert_yaxis(); _depth_axes(ax, th)

def trisurf_gps(ax, D, th):
    S = D['S']; rng = np.random.default_rng(3); n = 900
    x = rng.uniform(0, S.shape[1] - 1, n); y = rng.uniform(0, S.shape[0] - 1, n); z = S[y.astype(int), x.astype(int)]
    ax.plot_trisurf(x, y, z, cmap=_cm(th), linewidth=.2, edgecolor=th['grid'], antialiased=True); ax.invert_yaxis(); ax.set_zlim(0, 1.3); _depth_axes(ax, th)

def bubbles(ax, D, th):
    yy, xx = np.where(D['C'] > .5); v = D['C'][yy, xx]; ax.scatter(xx, yy, v, c=v, s=10 + 160 * v ** 2, cmap=_cm(th), alpha=.85, edgecolors='none', depthshade=True); ax.invert_yaxis(); _depth_axes(ax, th)

def stems(ax, D, th):
    yy, xx = np.where(D['C'] > .72); v = D['C'][yy, xx]; sel = np.argsort(-v)[:110]
    for a, b, c in zip(xx[sel], yy[sel], v[sel]): ax.plot([a, a], [b, b], [0, c], color=th['acc'][0], lw=.8, alpha=.8)
    ax.scatter(xx[sel], yy[sel], v[sel], c=v[sel], cmap=_cm(th), s=26); ax.invert_yaxis(); _depth_axes(ax, th)

def bars(ax, D, th):
    B = D['B']; X, Y = np.meshgrid(np.arange(B.shape[1]), np.arange(B.shape[0])); n = Normalize(0, 1)
    ax.bar3d(X.ravel(), Y.ravel(), np.zeros(B.size), .78, .78, .05 + B.ravel() * 6, color=_cm(th)(n(B.ravel())), shade=True); ax.invert_yaxis(); _depth_axes(ax, th, ('distance bin', 'depth bin', 'energy'))

def ribbons(ax, D, th):
    C = D['C']; xs = np.arange(C.shape[1]); cm = _cm(th)
    for k, r in enumerate(range(0, C.shape[0], 2)): ax.plot(xs, np.full_like(xs, r, float), C[r] + .0, color=cm(r / C.shape[0]), lw=1.2)
    ax.invert_yaxis(); _depth_axes(ax, th)

def voxels(ax, D, th):
    c = zoom(D['cube'], (.5, .7, .5), order=1); f = c > .28; cols = np.empty(f.shape + (4,)); cols[:] = _cm(th)(np.clip(c, 0, 1))
    ax.voxels(np.transpose(f, (2, 1, 0)), facecolors=np.transpose(cols, (2, 1, 0, 3)), edgecolor=th['bg'], linewidth=.2); _depth_axes(ax, th, ('distance', 'cross-line', 'depth'))

def quiver(ax, D, th):
    S = gaussian_filter(D['S'], 1.5); gy, gx = np.gradient(S); sx = slice(2, S.shape[1], 6); sy = slice(2, S.shape[0], 5)
    X, Y = np.meshgrid(np.arange(S.shape[1])[sx], np.arange(S.shape[0])[sy]); u, v = gx[sy, sx], gy[sy, sx]; m = np.hypot(u, v)
    u, v = u / (m.max() or 1) * 5, v / (m.max() or 1) * 5; w = np.full_like(u, .35)
    ax.plot_surface(*np.meshgrid(np.arange(S.shape[1]), np.arange(S.shape[0])), S, color=th['bg2'], alpha=.35, linewidth=0, rstride=2, cstride=2)
    ax.quiver(X, Y, S[sy, sx], u, v, w, length=1.0, normalize=False, color=_cm(th)(Normalize()(m).ravel()), linewidth=1.2, arrow_length_ratio=.35)
    ax.invert_yaxis(); ax.set_zlim(0, 1.3); _depth_axes(ax, th)

def donut(ax, D, th):
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 100), np.linspace(0, 2 * np.pi, 50)); R, r = 3, 1.1
    amp = _resample(D['S'], 50, 100); x = (R + r * np.cos(v)) * np.cos(u); y = (R + r * np.cos(v)) * np.sin(u); z = r * np.sin(v) * (.6 + .8 * amp)
    ax.plot_surface(x, y, z, facecolors=_cm(th)(amp), rstride=1, cstride=1, linewidth=0, shade=True); ax.set_box_aspect((1, 1, .45)); ax.set_axis_off()

def helix(ax, D, th):
    t = np.linspace(0, 10 * np.pi, 800); a = np.interp(np.linspace(0, 1, 800), np.linspace(0, 1, D['S'].shape[1]), D['S'].mean(0)); a = a / a.max()
    p = np.c_[np.cos(t) * (1 + a), np.sin(t) * (1 + a), t / 4]; seg = np.stack([p[:-1], p[1:]], 1)
    ax.add_collection3d(Line3DCollection(seg, colors=_cm(th)(a[:-1]), linewidths=2.4)); ax.auto_scale_xyz(p[:, 0], p[:, 1], p[:, 2]); ax.set_axis_off()

def sphere(ax, D, th):
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 100), np.linspace(0, np.pi, 50)); amp = _resample(D['S'], 50, 100)
    rr = 1 + .35 * amp; ax.plot_surface(rr * np.cos(u) * np.sin(v), rr * np.sin(u) * np.sin(v), rr * np.cos(v), facecolors=_cm(th)(amp), linewidth=0, rstride=1, cstride=1); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()

def cylinder(ax, D, th):
    amp = _resample(D['S'], 50, 100); u, z = np.meshgrid(np.linspace(0, 2 * np.pi, 100), np.linspace(0, 4, 50)); r = 1 + .5 * amp
    ax.plot_surface(r * np.cos(u), r * np.sin(u), 4 - z, facecolors=_cm(th)(amp), linewidth=0, rstride=1, cstride=1); ax.set_box_aspect((1, 1, 1.4)); ax.set_axis_off()

def terrain_lit(ax, D, th):
    Z = _resample(gaussian_filter(D['S'], 1), 100, 200); ls = LightSource(315, 40); rgb = ls.shade(Z, cmap=_cm(th), vert_exag=3, blend_mode='soft')
    X, Y = _grid(Z); ax.plot_surface(X, Y, Z * 14, facecolors=rgb, linewidth=0, antialiased=False, shade=False); ax.set_box_aspect((2, 1, .5)); ax.invert_yaxis(); ax.set_axis_off()

def slice_stack(ax, D, th):
    c = D['cube']; nz = c.shape[0]; X, Y = np.meshgrid(np.arange(c.shape[2]), np.arange(c.shape[1])); cm = _cm(th)
    for k in range(0, nz, 3):
        ax.plot_surface(X, Y, np.full_like(X, k, float), facecolors=cm(np.clip(c[k], 0, 1)), alpha=.55, linewidth=0, shade=False, rstride=1, cstride=1)
    ax.invert_zaxis(); _depth_axes(ax, th, ('distance', 'cross-line', 'depth'))

def isosurface(ax, D, th):
    from skimage.measure import marching_cubes
    c = gaussian_filter(np.pad(D['cube'], 1), .8); lv = .4 * c.max()
    v, f, n, _ = marching_cubes(c, lv); tri = Poly3DCollection(v[f], alpha=.95, linewidth=.1, edgecolor=th['grid'])
    z = v[f][:, :, 0].mean(1); tri.set_facecolor(_cm(th)(Normalize()(z))); ax.add_collection3d(tri)
    ax.set_xlim(0, c.shape[0]); ax.set_ylim(0, c.shape[1]); ax.set_zlim(0, c.shape[2]); ax.set_axis_off()

def histogram3d(ax, D, th):
    yy, xx = np.where(D['C'] > .5); H, xe, ye = np.histogram2d(xx, yy, bins=(12, 8)); X, Y = np.meshgrid(xe[:-1], ye[:-1], indexing='ij'); n = H / (H.max() or 1)
    ax.bar3d(X.ravel(), Y.ravel(), 0, (xe[1] - xe[0]) * .85, (ye[1] - ye[0]) * .85, H.ravel(), color=_cm(th)(n.ravel()), shade=True); ax.invert_yaxis(); _depth_axes(ax, th, ('distance', 'depth', 'count'))

def nebula(ax, D, th):
    c = D['cube']; z, y, x = np.where(c > .22); v = c[z, y, x]; rng = np.random.default_rng(1); j = rng.normal(0, .25, (3, len(v)))
    ax.scatter(x + j[0], y + j[1], z + j[2], c=v, s=3 + 30 * v ** 2, cmap=_cm(th), alpha=.5, edgecolors='none'); ax.invert_zaxis(); ax.set_axis_off()

def curtain(ax, D, th):
    g = D['gps']; C = _resample(D['C'], 40, len(g)); z = np.linspace(0, 12, 40)[:, None]
    X = np.tile(g[:, 0], (40, 1)); Y = np.tile(g[:, 1], (40, 1)); ax.plot_surface(X, Y, -z + 0 * X, facecolors=_cm(th)(C), linewidth=0, shade=False, rstride=1, cstride=1)
    ax.plot(g[:, 0], g[:, 1], 0 * g[:, 0], color=th['acc'][2], lw=2.2); _depth_axes(ax, th, ('east', 'north', 'depth'))

def polar_surface(ax, D, th):
    Z = _resample(D['S'], 40, 120); r, t = np.meshgrid(np.linspace(.15, 1, 40), np.linspace(0, 2 * np.pi, 120), indexing='ij')
    ax.plot_surface(r * np.cos(t), r * np.sin(t), Z, cmap=_cm(th), linewidth=0, rstride=1, cstride=1); ax.set_zlim(0, 1.4); ax.set_axis_off()

def ridgeline(ax, D, th):
    C = D['C']; xs = np.arange(C.shape[1]); cm = _cm(th)
    for i, r in enumerate(range(C.shape[0] - 1, -1, -3)):
        v = [(xs[0], 0)] + list(zip(xs, C[r])) + [(xs[-1], 0)]
        ax.add_collection3d(PolyCollection([v], facecolors=[cm(r / C.shape[0])], edgecolors=[th['fg']], linewidths=.5, alpha=.82), zs=r, zdir='y')
    ax.set_xlim(0, C.shape[1]); ax.set_ylim(0, C.shape[0]); ax.set_zlim(0, 1.2); ax.invert_yaxis(); _depth_axes(ax, th)

def cutaway(ax, D, th):
    c = D['cube']; nz, ny, nx = c.shape; cm = _cm(th); my, mx = ny // 2, nx // 2
    Xt, Yt = np.meshgrid(np.arange(nx), np.arange(ny)); ax.plot_surface(Xt, Yt, np.zeros_like(Xt, float), facecolors=cm(c[0]), shade=False, linewidth=0)
    Xf, Zf = np.meshgrid(np.arange(nx), np.arange(nz)); ax.plot_surface(Xf, np.full_like(Xf, my, float), Zf, facecolors=cm(c[:, my, :]), shade=False, linewidth=0)
    Yr, Zr = np.meshgrid(np.arange(ny), np.arange(nz)); ax.plot_surface(np.full_like(Yr, mx, float), Yr, Zr, facecolors=cm(c[:, :, mx]), shade=False, linewidth=0)
    ax.invert_zaxis(); _depth_axes(ax, th, ('distance', 'cross-line', 'depth'))


CHARTS = {  # name -> (function, caption, view_elev, view_azim)
    'surface': (surface, 'Amplitude surface', 32, -55), 'wireframe': (wireframe, 'Wireframe mesh', 30, -60),
    'contour3d': (contour3d, '3D contour lines', 30, -55), 'contour_floor': (contour_floor, 'Surface + floor contours', 28, -50),
    'trisurf_gps': (trisurf_gps, 'GPS triangulated surface', 32, -50), 'bubbles': (bubbles, 'Reflector bubbles', 25, -55),
    'stems': (stems, 'Stem lollipops', 28, -55), 'bars': (bars, 'Energy bars', 32, -55), 'ribbons': (ribbons, 'Trace ribbons', 28, -60),
    'voxels': (voxels, 'Voxel blocks', 26, -55), 'quiver': (quiver, 'Gradient arrows', 38, -55), 'donut': (donut, 'Radar donut', 35, -50),
    'helix': (helix, 'Amplitude helix', 22, -60), 'sphere': (sphere, 'Radar planet', 20, -60), 'cylinder': (cylinder, 'Core-sample cylinder', 18, -60),
    'terrain_lit': (terrain_lit, 'Lit terrain', 38, -60), 'slice_stack': (slice_stack, 'Depth slice stack', 24, -55),
    'isosurface': (isosurface, 'Iso-surface', 24, -55), 'histogram3d': (histogram3d, '3D histogram', 30, -55), 'nebula': (nebula, 'Energy nebula', 20, -55),
    'curtain': (curtain, 'Curtain along GPS track', 24, -55), 'polar_surface': (polar_surface, 'Polar surface', 35, -55),
    'ridgeline': (ridgeline, 'Ridgeline mountains', 30, -62), 'cutaway': (cutaway, 'Cut-away cube', 24, -50),
}


# ---------------------------------------------------------------- rendering
def render(name, D, th, size=(5.0, 4.4), dpi=72, azim=None, title=True):
    """Return a matplotlib Figure for chart `name` in theme `th` (a dict from themes.THEMES)."""
    from matplotlib.figure import Figure
    fn, cap, el, az = CHARTS[name]
    f = Figure(figsize=size, dpi=dpi, facecolor=th['bg'])
    bgax = f.add_axes([0, 0, 1, 1], zorder=-5); g = np.linspace(0, 1, 64)[:, None] * np.ones((1, 4))
    from matplotlib.colors import LinearSegmentedColormap as L
    bgax.imshow(g, aspect='auto', cmap=L.from_list('bg', [th['bg2'], th['bg']]), extent=[0, 1, 0, 1]); bgax.set_axis_off()
    ax = f.add_axes([-0.06, 0.0, 1.12, .97], projection='3d'); ax.set_facecolor('none')
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.pane.set_facecolor((0, 0, 0, 0)); a.pane.set_edgecolor(th['grid']); a.pane.set_alpha(.05); a._axinfo['grid']['color'] = th['grid'] + '33'
        a._axinfo['tick']['inward_factor'] = 0; a.set_tick_params(colors=th['fg'], labelsize=5)
    fn(ax, D, th); ax.view_init(el, az if azim is None else azim)
    if title:
        f.text(.5, .955, cap.upper(), ha='center', va='center', color=th['fg'], fontsize=11, fontweight='bold')
        f.text(.5, .02, 'GPRPy 3D  \u00b7  ' + th['title'], ha='center', color=th['acc'][0], fontsize=7)
    return f

"""One-file HTML report (all images embedded, works offline, opens fine on a phone)."""
import base64, io, html, datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib.figure import Figure
import studio3d_analysis as analysis

BG, FG = '#0b0f19', '#e6edf7'


def _img(fig):
    b = io.BytesIO(); fig.savefig(b, format='png', facecolor=BG, bbox_inches='tight'); b.seek(0)
    return 'data:image/png;base64,' + base64.b64encode(b.read()).decode()


def _style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_color('#556')
    ax.tick_params(colors=FG, labelsize=8)
    ax.xaxis.label.set_color(FG); ax.yaxis.label.set_color(FG); ax.title.set_color(FG)


def build_report(data, path, title='GPR report', twtt=None, pos=None, velocity=0.1, source=''):
    data = np.asarray(data, float)
    env = analysis.envelope(data)
    picks = analysis.pick_reflectors(env)
    world = analysis.picks_to_world(picks, twtt, pos, velocity)
    st = analysis.summary(data, env)
    ns, nt = data.shape
    x0, x1 = (float(pos[0]), float(pos[-1])) if pos is not None else (0, nt)
    depth = analysis.twt_to_depth(twtt, velocity) if twtt is not None else np.arange(ns, dtype=float)
    ext = [x0, x1, depth[-1], depth[0]]
    xl = 'distance (m)' if pos is not None else 'trace'
    yl = 'depth (m)' if twtt is not None else 'sample'
    vmax = np.percentile(np.abs(data), 99)

    figs = []
    f = Figure(figsize=(7.5, 3.6), dpi=110); ax = f.add_subplot(111)
    ax.imshow(data, aspect='auto', cmap='gray', vmin=-vmax, vmax=vmax, extent=ext)
    ax.set_title('Processed radargram'); ax.set_xlabel(xl); ax.set_ylabel(yl); _style(ax); figs.append(('Radargram', _img(f)))

    f = Figure(figsize=(7.5, 3.6), dpi=110); ax = f.add_subplot(111)
    ax.imshow(env, aspect='auto', cmap='turbo', vmin=0, vmax=np.percentile(env, 99.5), extent=ext)
    if len(world): ax.scatter(world[:, 0], world[:, 1], s=8 + 40 * world[:, 2], c='white', edgecolors='k', linewidths=.4)
    ax.set_title('Envelope + %d picked reflectors' % len(world)); ax.set_xlabel(xl); ax.set_ylabel(yl); _style(ax)
    figs.append(('Envelope & picks', _img(f)))

    f = Figure(figsize=(4.2, 3.6), dpi=110); ax = f.add_subplot(111)
    ax.plot(analysis.amplitude_vs_depth(env), depth, color='#35d0ff'); ax.invert_yaxis()
    ax.set_title('Amplitude vs depth'); ax.set_xlabel('relative amplitude'); ax.set_ylabel(yl); ax.grid(alpha=.15); _style(ax)
    figs.append(('Signal decay', _img(f)))

    rows = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (html.escape(k), html.escape(str(round(v, 3) if isinstance(v, float) else v))) for k, v in st.items())
    imgs = ''.join('<h2>%s</h2><img src="%s" alt="%s">' % (n, u, n) for n, u in figs)
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>
:root{{--bg:{BG};--fg:{FG};--ac:#35d0ff}}@media(prefers-color-scheme:light){{:root{{--bg:#f4f6fb;--fg:#12182a;--ac:#0a6cff}}}}
body{{margin:0;padding:14px;background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif;max-width:860px;margin:auto}}
img{{max-width:100%;border-radius:8px}}h1{{font-size:1.3rem}}h2{{font-size:1rem;color:var(--ac)}}
table{{border-collapse:collapse}}td{{padding:4px 12px;border-bottom:1px solid #8883;font-size:.85rem}}small{{opacity:.6}}
</style></head><body><h1>{html.escape(title)}</h1>
<small>{html.escape(source)} &middot; velocity {velocity} m/ns &middot; {datetime.date.today()}</small>
<h2>Quality summary</h2><table>{rows}</table>{imgs}</body></html>"""
    with open(path, 'w', encoding='utf-8') as fh: fh.write(page)
    return path, st, world

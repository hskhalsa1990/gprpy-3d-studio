import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio3d_analysis as analysis; import studio3d_export3d as export3d


def synth(ns=200, nt=120):
    rng = np.random.default_rng(0); d = rng.normal(0, .05, (ns, nt))
    for t in range(nt):                              # one hyperbola-like reflector
        s = int(60 + 0.01 * (t - 60) ** 2); d[s - 2:s + 3, t] += np.array([.3, 1, -1, 1, .3])
    return d


def test_envelope_positive_and_same_shape():
    d = synth(); e = analysis.envelope(d)
    assert e.shape == d.shape and (e >= 0).all()


def test_picks_found_near_reflector():
    e = analysis.envelope(synth()); p = analysis.pick_reflectors(e, percentile=99)
    assert len(p) > 0 and 50 < np.median(p[:, 0]) < 90


def test_depth_conversion():
    assert np.isclose(analysis.twt_to_depth(20, 0.1), 1.0)


def test_summary_keys():
    st = analysis.summary(synth())
    assert {'rms', 'snr_db', 'dynamic_range_db'} <= set(st)


def test_csv_and_ply(tmp_path):
    w = analysis.picks_to_world(analysis.pick_reflectors(analysis.envelope(synth()), 99))
    analysis.save_picks_csv(w, str(tmp_path / 'p.csv')); assert export3d.picks_to_ply(w, str(tmp_path / 'p.ply')) == len(w)


def test_obj_export(tmp_path):
    z, y, x = np.mgrid[:20, :20, :20]; cube = np.exp(-((x - 10) ** 2 + (y - 10) ** 2 + (z - 10) ** 2) / 30.)
    nv, nf = export3d.cube_to_obj(cube, str(tmp_path / 'c.obj'), 0.5); assert nv > 0 and nf > 0


def test_velocity_recovers_synthetic():
    import studio3d_velocity as velocity
    ns, nt, v = 300, 160, 0.12; tw = np.linspace(0, 150, ns); pos = np.linspace(0, 8, nt)
    d = np.random.default_rng(1).normal(0, .03, (ns, nt)); t0, x0 = 60., 4.
    for j, x in enumerate(pos):
        t = np.sqrt(t0 ** 2 + (2 * (x - x0) / v) ** 2); i = int(np.argmin(abs(tw - t)))
        d[i, j] += 1
    est, res = velocity.estimate(analysis.envelope(d), tw, pos)
    assert est is not None and abs(est - v) < 0.015


def test_all_charts_render_in_all_themes():
    import matplotlib; matplotlib.use('Agg')
    import studio3d_charts as charts; import studio3d_themes as themes
    D = charts.make_data(synth())
    for c in charts.CHARTS:
        for t in ('cyberpunk', 'matrix'):
            f = charts.render(c, D, themes.THEMES[t], size=(2, 1.8), dpi=40); f.canvas.draw()


def test_interactive_viewer_written(tmp_path):
    import studio3d_interactive as interactive
    p = interactive.build_viewer(str(tmp_path / 'v.html'), [('t', np.random.default_rng(0).random((10, 20)))])
    h = open(p, encoding='utf-8').read(); assert 'const DATA=' in h and '__DATA__' not in h and 'Cyberpunk' in h

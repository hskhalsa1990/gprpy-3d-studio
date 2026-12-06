"""Command-line tool:  python studio3d_main.py <command> ...

  report FILE [--out report.html] [--velocity 0.1] [--migrate]   HTML report with picks + quality numbers
  picks  FILE [--out picks.csv] [--ply picks.ply]                reflector table (distance, depth, amplitude)
  obj    CUBE.npz [--out cube.obj] [--level 0.5]                 iso-surface mesh from volume.py output
  velocity FILE [--vmin 0.05 --vmax 0.2]                       velocity from diffraction hyperbolas
  charts [FILE] [--out DIR] [--themes a,b] [--no-gif]          24 chart types x 8 epic themes + gallery.html
  viewer [FILE] [--out viewer.html]                              interactive 3D viewer (one offline HTML file)
  gif    FILE [--cmap turbo] [--out my.gif]                      360-degree 3D GIF
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np


def _load(a):
    import studio3d_pipeline as pipeline
    from gprpy import gprpyProfile
    d = pipeline.process(a.file, migrate=getattr(a, 'migrate', False), velocity=getattr(a, 'velocity', 0.1))
    p = gprpyProfile(a.file)
    tw, pos = np.asarray(p.twtt, float), np.asarray(p.profilePos, float)
    if len(tw) != d.shape[0]: tw = None
    if len(pos) != d.shape[1]: pos = None
    return d, tw, pos


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python studio3d_main.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for n in ('report', 'picks', 'gif', 'velocity'):
        s = sub.add_parser(n); s.add_argument('file'); s.add_argument('--velocity', type=float, default=0.1)
        s.add_argument('--migrate', action='store_true')
    sub.choices['report'].add_argument('--out', default='gpr_report.html')
    sub.choices['picks'].add_argument('--out', default='picks.csv'); sub.choices['picks'].add_argument('--ply', default='')
    sub.choices['velocity'].add_argument('--vmin', type=float, default=0.05); sub.choices['velocity'].add_argument('--vmax', type=float, default=0.2)
    sub.choices['gif'].add_argument('--out', default='my_radar_3d.gif'); sub.choices['gif'].add_argument('--cmap', default='turbo')
    c = sub.add_parser('charts'); c.add_argument('file', nargs='?', default=''); c.add_argument('--out', default='gallery_out')
    c.add_argument('--themes', default=''); c.add_argument('--charts', default=''); c.add_argument('--no-gif', action='store_true'); c.add_argument('--frames', type=int, default=24)
    v = sub.add_parser('viewer'); v.add_argument('file', nargs='?', default=''); v.add_argument('--out', default='viewer.html')
    o = sub.add_parser('obj'); o.add_argument('cube'); o.add_argument('--out', default='cube.obj'); o.add_argument('--level', type=float, default=0.5)
    a = ap.parse_args(argv)

    import studio3d_analysis as analysis; import studio3d_export3d as export3d
    if a.cmd == 'obj':
        z = np.load(a.cube); nv, nf = export3d.cube_to_obj(z['cube'], a.out, a.level); print('saved', a.out, nv, 'vertices', nf, 'faces'); return
    if a.cmd == 'viewer':
        import studio3d_interactive as interactive; import studio3d_gallery as gallery; import studio3d_charts as ch; import studio3d_pipeline as pipeline
        root = os.path.dirname(os.path.abspath(__file__))
        D = ch.make_data(pipeline.process(a.file)) if a.file else gallery.example_data(root)
        print('saved', interactive.from_data(D, a.out)); return
    if a.cmd == 'charts':
        import studio3d_gallery as gallery; import studio3d_charts as ch
        root = os.path.dirname(os.path.abspath(__file__))
        if a.file:
            import studio3d_pipeline as pipeline
            D = ch.make_data(pipeline.process(a.file))
        else:
            D = gallery.example_data(root)
        out = gallery.build(D, a.out, [t for t in a.themes.split(',') if t] or None, [c for c in a.charts.split(',') if c] or None, not a.no_gif, a.frames)
        print('gallery ready:', os.path.join(out, 'gallery.html')); return
    d, tw, pos = _load(a)
    if a.cmd == 'report':
        path, st, w = __import__('studio3d_report').build_report(
            d, a.out, title=os.path.basename(a.file), twtt=tw, pos=pos, velocity=a.velocity, source=os.path.basename(a.file))
        print('saved', path, '|', len(w), 'picks | SNR %.1f dB' % st['snr_db'])
    elif a.cmd == 'picks':
        w = analysis.picks_to_world(analysis.pick_reflectors(analysis.envelope(d)), tw, pos, a.velocity)
        print('saved', analysis.save_picks_csv(w, a.out), len(w), 'picks')
        if a.ply: export3d.picks_to_ply(w, a.ply); print('saved', a.ply)
    elif a.cmd == 'velocity':
        import studio3d_velocity as velocity
        if tw is None or pos is None: sys.exit('this file has no time/position axes')
        v, res = velocity.estimate(analysis.envelope(d), tw, pos, a.vmin, a.vmax)
        print('no clear hyperbolas found - try another file or range' if v is None else 'velocity ~ %.3f m/ns from %d hyperbolas' % (v, len(res)))
    elif a.cmd == 'gif':
        import studio3d_viewer3d as viewer3d
        print('saved', viewer3d.render_gif(d, a.out, a.cmap))


if __name__ == '__main__':
    main()

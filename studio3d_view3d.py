"""Make a dark 360-degree 3D GIF from YOUR OWN GPR file (.DZT, .DT1 ...) using GPRPy's real processing.
usage: python studio3d_view3d.py data.DZT [--cmap turbo] [--dewow 10] [--remmean 25] [--tpow 1.0]
                                       [--migrate --velocity 0.1] [--out my.gif]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio3d_pipeline as pipeline; import studio3d_viewer3d as viewer3d
p = argparse.ArgumentParser(); p.add_argument('file'); p.add_argument('--cmap', default='turbo'); p.add_argument('--out', default='my_radar_3d.gif')
p.add_argument('--dewow', type=int, default=10); p.add_argument('--remmean', type=int, default=25); p.add_argument('--tpow', type=float, default=1.0)
p.add_argument('--migrate', action='store_true'); p.add_argument('--velocity', type=float, default=0.1, help='m/ns, for --migrate'); a = p.parse_args()
d = pipeline.process(a.file, a.dewow, a.remmean, a.tpow, a.migrate, a.velocity)
print('saved', viewer3d.render_gif(d, a.out, a.cmap))

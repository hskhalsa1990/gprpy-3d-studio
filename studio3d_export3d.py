"""Export 3D GPR results to files other programs can open (Blender, MeshLab, CloudCompare, Excel).
- cube_to_obj : iso-surface of a cube from volume.py (.npz) -> Wavefront .obj
- picks_to_ply: reflector points -> .ply point cloud with colours"""
import numpy as np


def cube_to_obj(cube, path, level=0.5, spacing=(1.0, 1.0, 1.0)):
    """cube[z,y,x] with NaN = no data. Needs scikit-image."""
    from skimage.measure import marching_cubes
    c = np.nan_to_num(np.asarray(cube, float), nan=0.0)
    if not (c.min() < level < c.max()):
        level = float((c.min() + c.max()) / 2)
    v, f, n, _ = marching_cubes(c, level=level, spacing=spacing)
    with open(path, 'w') as o:
        o.write('# GPRPy studio3d iso-surface level=%.3f\n' % level)
        for p in v: o.write('v %.4f %.4f %.4f\n' % (p[2], p[1], -p[0]))      # x, y, depth below
        for q in n: o.write('vn %.4f %.4f %.4f\n' % (q[2], q[1], -q[0]))
        for t in f + 1: o.write('f %d//%d %d//%d %d//%d\n' % (t[0], t[0], t[1], t[1], t[2], t[2]))
    return len(v), len(f)


def picks_to_ply(picks_world, path):
    """picks_world rows: (x, depth, amplitude 0..1). Written as x, y=0, z=-depth."""
    p = np.asarray(picks_world, float)
    with open(path, 'w') as o:
        o.write('ply\nformat ascii 1.0\nelement vertex %d\n' % len(p))
        o.write('property float x\nproperty float y\nproperty float z\n')
        o.write('property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n')
        for x, d, a in p:
            o.write('%.4f 0 %.4f %d %d %d\n' % (x, -d, 255 * a, 80 + 100 * (1 - a), 255 * (1 - a)))
    return len(p)

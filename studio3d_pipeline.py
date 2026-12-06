"""Real GPRPy processing chain (dewow -> mean-trace removal -> t^p gain -> optional f-k migration)
used by the 3D tools. Uses GPRPy's own gprpyProfile, so results match the GUI."""
import numpy as np

def process(filename, dewow=10, rem_mean=25, tpow=1.0, migrate=False, velocity=0.1):
    """Return the processed profile as a 2D array (samples x traces). velocity in m/ns."""
    from gprpy import gprpyProfile
    p = gprpyProfile(filename)
    if dewow: p.dewow(int(dewow))
    if rem_mean: p.remMeanTrace(int(rem_mean))
    if tpow is not None: p.tpowGain(float(tpow))
    if migrate:
        try:
            p.setVelocity(float(velocity)); p.fkMigration()
        except NameError:
            print('WARNING: f-k migration skipped - run `python installMigration.py` once (needs internet) to enable it.')
    return np.asarray(p.data, float)

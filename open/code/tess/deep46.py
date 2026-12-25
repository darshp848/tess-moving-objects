"""Known asteroids down to V 24 on one chip, with tracks (the survey's list stops at V 21.5 inside 4.5 au).  deep46.py SEC CAM CCD"""
import os; os.environ['TESS_TRACK_V'] = '25'
from common import *
known.OUT = SC / 'knowndeep'; known.VMAX_FAST = 24.; known.VMAX_FAR = 24.
if __name__ == '__main__': L = known.load_known(*map(int, sys.argv[1:4]), use_horizons=False); V = np.array([o['V'] for o in L]); print(len(L), np.histogram(V, [0, 19, 20, 21, 22, 23, 24]))

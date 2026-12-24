"""Runs worker D's follow-up scripts (code_d/*.py, unchanged) for the peak S32 1-2 fast (815, 1533) and S5 1-2 fast (759, 697): only the data folder and the number of parallel requests are replaced.
  python run.py MODULE [arguments of that module]"""
import sys
sys.path[:0] = ['/home/user/fu', '/home/user/fu/tools/b', '/home/user/tess-moving-objects/results/followup/code_d']
from pathlib import Path
import zs
zs.D0 = Path('/home/user/data/fu/s32ztf')
zs.f.SITE['rubin'] = (-70.7494, -30.2446, 2663)          # Vera Rubin Observatory, X05
_T = zs.ThreadPoolExecutor; zs.ThreadPoolExecutor = zs.f.ThreadPoolExecutor = lambda n: _T(min(n, 4))          # at most 4 requests at a time
if __name__ == '__main__':
    import importlib; m = importlib.import_module(sys.argv[1]); assert m.D0 == zs.D0; sys.argv = sys.argv[1:]; m.main()

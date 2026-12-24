"""Common setup for the p3 scripts: E's code on the path, own image directory."""
import os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('NUMBA_NUM_THREADS', '1')
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, '..', 'code_e'), '/root/work/fu13/b/tools/b', os.path.join(H, '..', '..', '..')]
import pix
W = '/root/work/g_p3/'; pix.D = W + 'img/'

"""Session G: orbit cloud of one TESS peak from its saved sky track (worker E's cloud.py), saved for itf_cloud.py. mkcloud.py KEY STEM X SECTOR (tracks in /root/work/g_o/known/)."""
import os, sys, pickle
os.environ['TESS_KNOWN_CACHE'] = '/root/work/g_b/cache'
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import cloud as c
k, stem, x, sec = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); W = '/root/work/g_o/'; c.PEAKS = {k: (stem, x, sec)}; c.R = W + 'known/'
t, h = c.track(stem, x); S = c.cloud(sec, t, n=4000); pickle.dump((S, []), open(W + k + '.pkl', 'wb')); print(k, h['id'], 'z %.1f' % h['z'], 'r', c.pc(S['el']['r'])[1:4])

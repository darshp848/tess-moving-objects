"""Control: the cloud of the peak moved onto a known object.  ctl.py DESIGNATION OUT.pkl"""
import run, sys, pickle; from zs import D0, known_cloud
h, S = pickle.load(open(D0 / 'orbitJ.pkl', 'rb')); S2 = known_cloud(S, sys.argv[1]); pickle.dump((h, S2), open(D0 / sys.argv[2], 'wb'))

"""TESS place relative to the Earth centre (JPL Horizons, ICRF, au, au/day) for the sectors of A33, A34, A35 -> Q_DL/tess_geo.npy (JD TDB, x y z vx vy vz)."""
import os, re, requests, numpy as np
R = []
for a, b in (('2019-02-01', '2019-03-02'), ('2020-11-18', '2020-12-19'), ('2023-08-23', '2023-09-22')):
    t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND="'-95'", EPHEM_TYPE='VECTORS', CENTER="'500@399'", START_TIME=f"'{a}'", STOP_TIME=f"'{b}'", STEP_SIZE="'1h'", VEC_TABLE='2', REF_PLANE='FRAME', OUT_UNITS='AU-D', CSV_FORMAT='YES'), timeout=60).text
    R += [[float(v) for v in [l.split(',')[0]] + l.split(',')[2:8]] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
R = np.array(R); np.save(os.environ['Q_DL'] + '/tess_geo.npy', R); print(R.shape, R[0])

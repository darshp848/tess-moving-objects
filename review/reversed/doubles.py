"""Which surveyed CCD-sectors have two archive files for the same exposure?  Lists keys only (no image download).

  python review/reversed/doubles.py        writes review/reversed/doubles.csv

Two `ffic` keys count as a double if their file-name times differ by less than 60 s (the cadence is 1800 s, 600 s or 200 s).
"""
import sys, re, csv, json
from pathlib import Path
from datetime import datetime
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent))
from search import load
t = csv.DictReader(open(HERE / 'table.csv')); F = sorted({tuple(map(int, re.match(r's(\d+)_(\d)_(\d)', r['field']).groups())) for r in t})
rows = []
for sec, cam, ccd in F:
    k = load.frames(sec, cam, ccd); T = np.array([datetime.strptime(re.search(r'tess(\d{13})-', x)[1], '%Y%j%H%M%S').timestamp() for x in k]); d = np.diff(T); j = np.where(d < 60)[0]
    b0 = (T - T[0]) / 86400
    r = dict(field=f's{sec:04}_{cam}_{ccd}', keys=len(k), doubles=len(j), first_double=k[j[0]].split('/')[-1][:18] if len(j) else '', last_double=k[j[-1]].split('/')[-1][:18] if len(j) else '',
             day_from_start_first=round(float(b0[j[0]]), 2) if len(j) else '', day_from_start_last=round(float(b0[j[-1]]), 2) if len(j) else '', span_days=round(float(b0[-1]), 2), max_gap_s=int(d.max()), triples=int(((d[1:] < 60) & (d[:-1] < 60)).sum()))
    rows.append(r); print(r, flush=True)
w = csv.DictWriter(open(HERE / 'doubles.csv', 'w', newline=''), list(rows[0])); w.writeheader(); w.writerows(rows)

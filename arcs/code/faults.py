"""Named doubts for each position of A19 and A24 in positions.json."""
import json, pred
F = pred.R / 'positions.json'; P = json.load(open(F))
D = {'1534609p': ['stars and object are trails 31 pixels long; a dead column crosses the trail 8 to 9 pixels from its middle', 'time from UTC-OBS plus half the exposure, no shutter times'],
 '1534610p': ['stars and object are trails 30 pixels long', 'the second program lies 0.16 arcsec east (0.9 sigma)', 'time from UTC-OBS plus half the exposure, no shutter times'],
 'decam-193623-N20': ['S/N 6.0', 'rule 3: only one other night (16 December 2018) is deep enough by our estimate; four more nights are empty at S/N 2.4 or less but shallower'],
 'decam-286349-S5': ['0.43 arcsec (2.7 sigma) east of the orbit', 'S/N 5.3 in the first program, 4.5 in the second', 'g 22.4, 0.9 mag brighter than two weeks later: noise or a faint fixed source may have a part in it', 'let in by the planted-copy clause of rule 2 after the review; the orbit is given with and without it'],
 'decam-289629-N19': ['20 pixels from the edge of the good area by the first program (34 from the chip edge by the second); no error was added'],
 'decam-289670-N19': ['wider than 96% of planted copies in the second program'], 'decam-289711-N19': [], 'decam-289797-N19': ['S/N 5.4'], 'decam-289843-N19': [], 'decam-289885-N19': [],
 'decam-414278-N14': ['S/N 5.7 in the first program, 4.4 in the second'], 'decam-420184-N1': ['S/N 5.4'], 'decam-420185-N1': [],
 'decam-862902-N3': ['narrow and long in the free fit of the second program (width 0.47, axis ratio 2.1), normal in the first (0.95; plain Gaussian axis ratio 1.36); a cosmic ray on top is possible'], 'decam-960161-S26': [],
 'decam-1320908-N18': ['2.3 sigma east of the orbit; narrower than 97.5% of planted copies in the second program; seeing 1.6 arcsec'], 'decam-1320909-S29': ['seeing 1.6 arcsec']}
A = {}; [A.setdefault(k.split('-')[1], []).extend(v['measured']) for k, v in json.load(open(pred.R / 'work/A19_asteroids.json')).items()]
for o in ('A19', 'A24'):
    for p in P[o]['positions']:
        m = [a for a in A.get(p['expnum'], []) if a['sn'] > 8 and abs(a['across']) < 1]; p['faults'] = D[p['image']] + ([] if m else ['time not checked with an asteroid in this image'])
        if m: p['asteroid_check'] = [dict(name=a['name'], sn=a['sn'], along_arcsec=a['along'], across_arcsec=a['across'], time_error_s=a['time_error_s'], trail_arcsec=a['trail_arcsec']) for a in m]
json.dump(P, open(F, 'w'), indent=1)

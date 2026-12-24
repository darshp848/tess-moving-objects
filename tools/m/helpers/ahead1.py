"""ahead1.py FIELD MODE X Y : where one peak should be in other sectors (session P's cloud and headers, unchanged)"""
import sys; a = sys.argv[1:]; sys.argv = ['x']
import third, ahead
t = third.track(a[0], a[1], float(a[2]), float(a[3])); D, P = ahead.cloud(t); CL = ahead.claims(); print(len(P), 'orbits')
for r in third.rows(D, P, skip=(t['sector'],)):
    st = CL.get((r['sector'], r['cam'], r['ccd'])); print(f"S{r['sector']} {r['cam']}-{r['ccd']}: {r['share']:.0%} x {r['xr'][0]:.0f} to {r['xr'][1]:.0f} y {r['yr'][0]:.0f} to {r['yr'][1]:.0f} {r['v']:.1f} px/day", 'claimed: ' + ' '.join(st) if st else 'free')

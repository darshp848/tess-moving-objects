"""Other nights at the same sky places (rule R3): list and download."""
import sys,json; sys.path[:0]=['/home/user/tess-moving-objects/mpc/code']; import fetch as f
S=f.D+'../../'; H={r['name']:r for r in json.load(open(S+'a11/hits.json'))}; H.pop('c4d_181101_053858'); O={}
cl={c['image']:c for c in json.load(open(S+'shared/claimed.json'))['A11']}
for n,r in H.items():
    q=cl.get(n,r); L=f.list_exposures(round(q['ra'],5),round(q['dec'],5)); f.gaia(q['ra'],q['dec']); O[n]=[l for l in L if abs(l['mjd']-r['mjd'])>.5]; print(n,r['filt'],[(l['name'],l['filt'],l['exptime'],l['x'],l['y']) for l in O[n]],flush=True)
json.dump(O,open(S+'a11/refs.json','w'),indent=0)
for n in O:
    for l in O[n]:
        try: f.ccd(l['lay'],l['id'])
        except Exception as e: print(l['id'],repr(e)[:100],flush=True)
for n in ('c4d_181002_055315','c4d_181103_042924','c4d_140813_095040'):
    q=cl[n]
    try: print(f.ps1(q['ra'],q['dec']),f.ls(q['ra'],q['dec']),flush=True)
    except Exception as e: print(n,repr(e)[:200],flush=True)
print('done')

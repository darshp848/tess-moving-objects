import sys; from pk import *
C=np.load(W+sys.argv[1]); R=[r for r in json.load(open(W+f'ss_{PKN}.json')) if r['archive']=='decam']
import collections
for m in sys.argv[2:]:
    r=[x for x in R if m in x['image']][0]; o=pred(C,[r['mjd']])[0]
    v=[]
    for dx in (-.15,0,.15):
        for dy in (-.15,0,.15): v+=[l for l in lst2(o[0]+dx,o[1]+dy) if l['image'][4:17]==m]
    try:
        s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f"{o[0]:.6f},{o[1]:.6f}",SIZE='0.01'),timeout=60).text; f=sorted(set(re.findall(r'c4d_%s[\w.]*'%m[:10],s))); st=len(s)
    except Exception as e: f=repr(e)[:80]; st=0
    print(m,r['filt'],'%.6f %.6f'%o[:2],'sd',np.sqrt(np.diag(o[2])).round(2),'viewer chips within 0.2 deg:',sorted({l['chip'] for l in v})[:6],'SIA',f[:6] if not isinstance(f,str) else f,st,flush=True)

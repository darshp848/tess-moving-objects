# the ten sky places of one set on every other night: S/N there, night by night
from ana import *
import sys
s=int(sys.argv[1]); SP=setpos(); J=json.load(open(f'detail_{s}.json')) if 0 else None; sh=np.array([q for q in json.load(open('sets.json')) if q['set']==s][0]['A_shift']); o={}
for i,k in enumerate(KS):
    c=load(k); o[k]=[]
    for f in sorted(glob.glob(f'cut/{k}__*.npz')):
        z=np.load(f)
        if str(z['name'])==k: continue
        I=Im(f,c,k)
        if not I.ok: continue
        F,E,B,Eb=I.maps(); x,y=I.bwd([SP[s,i,0]+sh[0]],[SP[s,i,1]+sh[1]])[0]; xi,yi=int(round(x)),int(round(y))
        if not(5<xi<2*H-5 and 5<yi<2*H-5) or not np.isfinite(F[yi,xi]): continue
        q=(F/E)[yi-2:yi+3,xi-2:xi+3]; o[k].append((I.name,round(float((F/E)[yi,xi]),1),round(float(np.nanmax(q)),1),round(float((B/Eb)[yi,xi]),1)))
    print(k,'nights: S/N at place, peak within 0.5 arcsec, aperture S/N',o[k],flush=True)
json.dump(o,open(f'others_{s}.json','w'))

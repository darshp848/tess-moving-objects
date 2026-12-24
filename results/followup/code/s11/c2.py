import ap; ap.MK=(1.,1.25)
from mf import *
from datetime import datetime
X=json.load(open(SC/'cc.json')); L=[x for x in X if 'E3' in x[0]]+[x for x in X if 'UN271' in x[0]][:3]+[x for x in X if 'F2' in x[0]][:2]+[x for x in X if 'Q2' in x[0]][:2]
for des,ref,b,e,m,mag,r in L:
    q=dict(format='text',COMMAND=f"'{des}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'807'",START_TIME=f"'JD{m+2400000.5-.01:.6f}'",STOP_TIME=f"'JD{m+2400000.5+.01:.6f}'",STEP_SIZE="'2'",QUANTITIES="'1'",CSV_FORMAT="'YES'",ANG_FORMAT="'DEG'")
    t=known.get('https://ssd.jpl.nasa.gov/api/horizons.api',q,tries=4).text; z=[x.split(',') for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; ra,de=float(z[1][3]),float(z[1][4])
    try: F=Frame(decam(ref,ra,de),ra,de,b); o=measure(F,EXP.get(b,20.3),(1.3,3,5,10),rad=2.)
    except Exception as ex: print(des,ref,b,'failed',type(ex).__name__,str(ex)[:60],flush=True); continue
    print(des[4:],ref,b,e,'r',round(r,1),'T',mag,{k:dict(sn=v['sn'],mag=round(EXP.get(b,20.3)-2.5*np.log10(max(v['A'],1e-3)),1),off=[round(float(a),1) for a in v['off']],p=v['p']) for k,v in o.items()},flush=True)

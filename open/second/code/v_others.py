"""Do the other strong peaks hold in all parts of the night? S/N in quarters and share of the strongest image. usage: v_others.py DIR 0 0 0 0 out.json"""
import sys,json,numpy as np; from v_measure import *
r=json.load(open(D+"/regions.json")); out=[]
for nm in r:
    for s,x,y,a_,b_ in r[nm]["peaks"]:
        if s<6 or max(abs(x),abs(y))>340: continue
        a,b=Loc(int(x),int(y)).ab([x,y,a_,b_]); q=[round(float(a[k:k+12].sum()/np.sqrt(b[k:k+12].sum())/1.72),1) for k in(0,12,24,36)]; w=int(np.argmax(a)); c=np.ones(48,bool); c[w]=0; v=[round(float(a[c].sum()/np.sqrt(b[c].sum())/1.72),1)]
        out.append(dict(direction=nm,sn=s,x=x,y=y,quarters=q,strongest_image=w+1,sn_without_it=v[0])); print(out[-1])
r["checks"]=out; json.dump(r,open(sys.argv[-1],"w"),indent=1)

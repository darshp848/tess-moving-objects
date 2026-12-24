"""Tests 1 to 3 of nulls.py. Waits for strips; resumable through nulls.json."""
import nulls, json, time, sys, os, subprocess, numpy as np
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'results' if '__file__' in globals() else Path('../results'); part=sys.argv[1]; fo=OUT/f'nulls_{part}.json'
R=json.load(open(fo)) if fo.exists() else {}
def save(): t=fo.with_suffix('.tmp'); json.dump(R,open(t,'w'),indent=1,default=float); t.rename(fo)
def rec(b,f):
    o=json.loads(subprocess.run(['git','show',f'origin/{b}:{f}'],capture_output=True,text=True,cwd=OUT.parent).stdout); return o.get('peaks',o)
REC={'s23a':('lead','results/part-gates/s0023_1_2_slow.json'),'s19d1':('lead','results/part-gates/s0019_1_4_slow.json'),'s19d2':('lead','results/part-gates/s0019_1_4_slow.json'),'s19d3':('lead','results/part-gates/s0019_1_4_slow.json'),'s19b':('lead','results/part-gates/s0019_1_2.json'),'s19a':('lead','results/part-gates/s0019_1_1_slow.json'),'s2':('survey-b','results/part-b/s0002_1_1_slow.json'),'s29':('survey-b','results/part-b/s0029_1_1_slow.json'),'s1':('survey-m','results/part-b/s0001_1_2_slow.json'),'s28':('survey-m','results/part-b/s0028_1_2_slow.json'),'s50':('archive-hunt','results/part-epoch2/s0050_1_2_slow.json')}
FF={}
def strip(n):
    if n not in FF:
        while not Path(f'data/{n}/done').exists(): time.sleep(3)
        F=nulls.Strip(f'data/{n}','fast' if n=='s19b' else 'slow'); FF[n]=F,rec(*REC[n])
    return FF[n]
strong=lambda P:[h for h in P['fwd'] if h['z']>=7.5 and h.get('good')]
def claim(key,n,h,sign=1,**k):
    if key in R: return
    F,P=strip(n); t=time.time(); r=nulls.test(F,h,sign,avoid=nulls.avoid_list(F,strong(P),skip=(h['x'],h['y']) if sign>0 else None),**k); r.update(strip=n,recorded_z=h['z'],recorded_z_before_localise=h.get('z0loc'),recorded_unit=h.get('u'),rough=h.get('rough'),seconds=time.time()-t); R[key]=r; save()
    b=r.get('best'); print(key,'rec z',round(h['z'],2),'z',round(r['z'],2),'sd',round(r['raw']['sd'],3),'in sd',round(r['raw']['claim_in_sd'],2),'raw chance',r['raw']['chance'],'best',b and (round(b['mean'],2),round(b['sd'],2),round(b['max'],2),round(b['claim'],2),b['chance']),round(time.time()-t),flush=True)
def near(n,x,y,w='fwd'): F,P=strip(n); return min(P[w],key=lambda h:np.hypot(h['x']-x,h['y']-y))
if part=='claims':
    for k,n,x,y in [('A1_S23','s23a',729.4,253.2),('A23_S2','s2',582.6,791.5),('A25_S1','s1',682.3,604.2),('A1_S50','s50',1306.5,211.9),('A23_S29','s29',962.8,653.5),('A25_S28','s28',756.5,1701.7)]:
        h=near(n,x,y); claim(k,n,h)
        F,P=strip(n); a,b=F.rows; T=[q for q in P['rev'] if q.get('good') and q['z']<15 and a<=q['y']<b]; q=max(T,key=lambda q:q['z'],default=None)
        al=[q['z'] for q in P['rev'] if q.get('good') and q['z']<15]
        tm={}
        for w in P['rev']:
            if w.get('good') and w['z']<15 and 'tx' in w: tm[(w['tx'],w['ty'])]=max(tm.get((w['tx'],w['ty']),0),w['z'])
        R[k+'_reversed_list']=dict(rows=[a,b],in_rows=len(T),top_in_rows=q and q['z'],top_all=max(al,default=None),n_all=len(al),as_high=sum(z>=h['z'] for z in al),tiles_with_peak=len(tm),same_tile=tm.get((h['tx'],h['ty']))); save()
        if q: claim(k+'_top_reversed',n,q,-1)
if part=='known':
    for k,n,nm in [('Makemake_S23','s23a','Makemake'),('2010WD81_S19','s19d1','2010 WD81'),('2018RW137_S19','s19d1','2018 RW137'),('2003VS2_S19','s19d2','2003 VS2'),('Chaos_S19','s19d3','Chaos'),('Bienor_S19_fast','s19b','Bienor'),('2006UX184_S19_fast','s19b','2006 UX184'),('2026XZ5_S19','s19a','2026 XZ5')]:
        F,P=strip(n); h=max((h for h in P['fwd'] if any(nm in q['name'] for q in h.get('known') or [])),key=lambda h:h['z']); claim(k,n,h)
if part=='empty':
    # fixed before the run: 10 areas, two per strip, 20 random places each; one shared list of local bests per area
    for i in range(10):
        n=['s23a','s19d1','s19d2','s2','s1'][i%5]; key=f'area{i}'
        if key in R: continue
        F,P=strip(n); rng=np.random.default_rng(100+i); av=nulls.avoid_list(F,strong(P)); y0,y1=F.rows; t=time.time(); cx,cy=rng.uniform(200,1848),rng.uniform(y0+110,y1-110); c=F.ctx(int(cx)//256*256,int(cy)//256*256)
        # list: places within 150 px of the centre
        B=nulls.BOX; nulls.BOX=150.; C=nulls.draw(F,c,cx,cy,5400,rng,av); q,zb=c.best(C); X,Y,_,_=c.paths(q); ok=~nulls.close(X,Y,av)&(zb>-9); nulls.BOX=50.; E=nulls.draw(F,c,cx,cy,20,rng,av); nulls.BOX=B
        zr0=c.zc(E); eb,ez=c.best(E); XE,YE,_,_=c.paths(E); XB,YB,_,_=c.paths(eb); L=[]
        for j in range(len(E)):
            own=[(np.c_[XE[j],YE[j]],nulls.NEAR)]; N=nulls.draw(F,c,E[j,0],E[j,1],4000,rng,av+own); a=nulls.stat(c.zc(N),float(zr0[j]))
            k=ok&(abs(C[:,0]-E[j,0])<B)&(abs(C[:,1]-E[j,1])<B)&~nulls.close(X,Y,[(np.c_[XB[j],YB[j]],nulls.NEAR)]); b=nulls.stat(zb[k],float(ez[j]))
            L.append(dict(x=float(E[j,0]),y=float(E[j,1]),raw_z=float(zr0[j]),raw_sd=a['sd'],raw_chance=a['chance'],best_z=float(ez[j]),n_best=b['n'],best_chance=b['chance']))
        R[key]=dict(strip=n,centre=[cx,cy],places=L,seconds=time.time()-t); save(); print(key,n,'raw<.01',sum(l['raw_chance']<.01 for l in L),'best<.01',sum(l['best_chance']<.01 for l in L),'nbest',min(l['n_best'] for l in L),'sd',round(np.mean([l['raw_sd'] for l in L]),3),round(time.time()-t),flush=True)
print('done',part,flush=True)

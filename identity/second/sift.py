"""Apply the limits of RULES.md to screen.json: tracklets, place, motion; and the looser looks."""
import json,sys
from collections import defaultdict,Counter
from screen import *
z=json.load(open(HERE+'/screen.json')); L=load(sys.argv[1]); tab,gs,sig=tables(L); ix={k[0]:i for i,k in enumerate(L)}
def pred(k,jd,stn,sat):
    st=np.array([x or (np.nan,)*3 for x in sat],float); tt,o,ok=observer(jd,stn,st); return radec(tab[ix[k]],TS,H,tt,o,sun(tt))
def name(l,t): return (t[:12].strip() if l in('itf','unn','cmt') else t)
res={}; kept_all=[]
for k in [x[0] for x in L]:
    known=k in('A6','A7'); G=defaultdict(list)
    for r in z['rows'].get(k,[]): G[(r[0],name(r[0],r[8]),r[4],int(np.floor(r[1]-.0)))].append(r)
    c=Counter(); mo=Counter(); near5=[]; shift=[]; ownc=Counter()
    for key,R in G.items():
        l,n,stn,_=key
        own='TMO' in n or 'TMO' in R[0][8]
        R.sort(key=lambda r:r[1]); jd=np.array([r[1] for r in R]); e=np.array([r[5] for r in R]); nn=np.array([r[6] for r in R]); lim=30+5*R[0][7]
        d=np.hypot(e,nn); inside=d.min()<=lim; span=np.ptp(jd); good=True; mm=None
        if span>.0008:
            p=pred(k,jd[[0,-1]],[stn]*2,[R[0][9],R[-1][9]]); dt=span*24
            our=np.array([(p[1,0]-p[0,0]+np.pi)%(2*np.pi)-np.pi,p[1,1]-p[0,1]])*AS*[np.cos(p[0,1]),1]/dt
            t=jd-jd.mean(); th=np.array([(t@e)/(t@t),(t@nn)/(t@t)])/24; dm=np.hypot(*th); mm=(float(np.hypot(*our)),float(dm))
            if span>.02: good=dm<=max(3,.2*np.hypot(*our))
        if inside:
            if own: ownc[l]+=1; continue
            c[l]+=1; 
            if good: mo[l]+=1; kept_all.append(dict(obj=k,list=l,name=n,stn=stn,jd=float(jd[0]),n=len(R),span=float(span),sep=float(d.min()),lim=float(lim),motion=mm,lines=[r[8] for r in R]))
            else: c[l+':motion only']+=1
            if not good and mm and mm[1]<8: near5.append(('motion-fail<8"/h',l,n,stn,round(float(jd[0]),3),len(R),round(float(d.min()),1),round(lim,1),mm))
        elif d.min()<300 and not own and mm and mm[1]<max(3,.35*mm[0]): near5.append(('within 5 arcmin',l,n,stn,round(float(jd[0]),3),len(R),round(span,3),round(float(d.min()),1),round(lim,1),[round(x,2) for x in mm]))
        # wrong date by one day (also half a day, one hour, thirty minutes)
        if not inside and not own:
            for q in (-1,1,-.5,.5,1/24,-1/24):
                p=pred(k,jd[:1]+q,[stn],[R[0][9]])[0]; a=np.radians(R[0][2]); de=np.radians(R[0][3])
                s=np.hypot(((a-p[0]+np.pi)%(2*np.pi)-np.pi)*np.cos(de),de-p[1])*AS
                if s<=5+5*R[0][7] and (mm is None or mm[1]<max(3,.35*mm[0])): shift.append((q,l,n,stn,round(float(jd[0]),3),len(R),round(s,1),mm))
    res[k]=dict(in_place=dict(c),kept=dict(mo),own=dict(ownc),nearest={x.split('|')[1]:[round(v[0],1),v[1][:80]] for x,v in z['near'].items() if x.startswith(k+'|')},not_testable={x.split('|')[1]:v for x,v in z['nt'].items() if x.startswith(k+'|')},loose=near5,wrong_date=shift)
    print('\n==',k,'S max %.0f'%(3*sig[ix[k]].max()),'in place',dict(c),'KEPT',dict(mo),'own',dict(ownc),'nt',res[k]['not_testable'])
    print('  nearest',{a:(b[0],b[1][:25]) for a,b in res[k]['nearest'].items()})
    for x in near5[:12]: print('  ',x)
    if len(near5)>12: print('   ...',len(near5))
    for x in shift[:8]: print('   date shift',x)
    if len(shift)>8: print('   ...',len(shift))
json.dump(res,open(HERE+'/screen_result.json','w'),indent=0,default=float); json.dump(kept_all,open(HERE+'/kept.json','w'),indent=0)
for k in ('A11','A14','A6','A7'): 
    q=[(x['list'],x['name'],x['n'],round(x['sep']),round(x['lim'])) for x in kept_all if x['obj']==k]; print(k,len(q),sorted(q,key=lambda t:t[3]/t[4])[:25])

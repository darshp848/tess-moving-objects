"""Chance-pair rate: every crossing moved by its own random 2 to 5 arcmin offset, so that real pairs are broken but the
density pattern stays. Compared with a uniform-density estimate. usage: chance.py clean.npz [n]"""
import sys,numpy as np
import tracklets as T
from scan import ecl
d=dict(np.load(sys.argv[1]));n=int(sys.argv[2]) if len(sys.argv)>2 else 5;jd=d['jd'];cs,ce=T.crossings(jd);cid=np.repeat(np.arange(len(cs)),ce-cs);i,j=T.build(d);dt=(jd[j]-jd[i])*24;real=np.array([(dt<3).sum(),(dt>=3).sum()]);out=[]
for s in range(n):
    r=np.random.default_rng(s);a=r.uniform(2,5,len(cs))/60;f=r.uniform(0,2*np.pi,len(cs));q=dict(d);q['dec']=d['dec']+(a*np.sin(f))[cid];q['ra']=d['ra']+(a*np.cos(f))[cid]/np.cos(np.radians(d['dec']));i,j=T.build(q);t=(jd[j]-jd[i])*24;out.append([(t<3).sum(),(t>=3).sum()])
out=np.array(out);print('pairs as observed 1.8 h, 4.2 h',real,' moved skies mean',out.mean(0),'sd',out.std(0).round(1),' excess (real objects)',real-out.mean(0))
# uniform estimate per 0.25 deg cell
l,b=ecl(d['ra'],d['dec']);x=(l-l.min() if np.ptp(l)<200 else (l+180)%360);cell=np.floor(x/.25).astype(int)*4096+np.floor((b+90)/.25).astype(int);k,c=np.unique(cid*(1<<26)+cell,return_counts=True);w=(c*(c/ (0.0625*np.cos(np.radians(b.mean()))))).sum()/c.sum();print('density felt by a detection, per sq deg and crossing',round(w,1),'median cell',np.median(c)/0.0625)

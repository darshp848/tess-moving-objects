import sys; sys.argv=['j12.py','sim','sim']
from env import *
s=open(SC/'j12.py').read(); s=s[:s.index('CL = clouds')].replace("mode, DIR = sys.argv[1], Path(sys.argv[2])","mode, DIR = 'july', SC/'arch'"); exec(s)
for r in JULY:
    a,h=reduce_raw(r); m=C1; ra,de,_,_=f.Cloud(C1,300,-360,20,h=4.).middle(r['mjd'],'decam'); t=Tied(a,h,ra,de,'r'); F=Frame([(a,t)],ra,de,'r'); b=a[1000:1400,300:700]; print(r['f'],'zp counts per nMgy',round(float(F.zp),1),'reduced sky',np.median(b).round(1),'pixel noise',(1.48*np.median(np.abs(b[:,1:]-b[:,:-1]))/1.414).round(2),'good',F.good.mean().round(2))

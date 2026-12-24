from env import *
from search import followup as f
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,2000,-3400,2800); mj0=C.T0-2400000.5; print('mjd0',mj0)
for d in (-3300,-3000,-2500,-2190,-1825,-1460,-1095,-730,-365,-180,-90,-60,-32,-16,-8,0,8,16,32,60,90,120,180,365,480,730,1095,1460,1825,2190,2557): print(d,np.round(C.middle(mj0+d),3),flush=True)
for w in (90,):
    z,b=f.ztf_list(C,w); json.dump(z,open('ztf_list.json','w')); print(len(z),'no answer',b)
    from collections import Counter
    print(Counter((r['filt'],int(r['day']//10*10)) for r in z)); print([(round(r['mjd'],3),r['filt'],round(r['maglim'],1)) for r in z][:200])

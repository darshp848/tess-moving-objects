import sys,re,json; sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import numpy as np,pickle
import archives as A
from search import followup as f
h,S=pickle.load(open('orbit.pkl','rb')); C=f.Cloud(S,8000,-60,60,seed=3,h=2.); m0=C.T0-2400000.5
from astropy.time import Time
for t,exp in (('2019-01-11T02:43:13',450),('2019-01-12T02:42:02',520)):
    m=Time(t).mjd+exp/2/86400; ra,de,L,W=C.middle(m,'decam'); E,N=f.offsets(C.at(m,'decam'),ra,de); print(t,'day',round(m-m0,3),'middle',round(ra,5),round(de,5),'95% size arcmin',round(L,2),round(W,2),'extremes E',np.percentile(E,[0,.5,99.5,100]).round(),'N',np.percentile(N,[0,.5,99.5,100]).round())
    for dx,dy in ((0,0),(-40,0),(40,0),(0,20),(0,-20)):
        s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{ra+dx/3600:.5f},{de+dy/3600:.5f}',SIZE='0.002'),timeout=90).text
        fl=re.findall(r'<FIELD[^>]*name="([^"]*)"',s); R=[dict(zip(fl,(v.replace('&amp;','&') for v in re.findall(r'<TD>(.*?)</TD>',q,re.S)))) for q in re.findall(r'<TR>(.*?)</TR>',s,re.S)]
        print(' ',dx,dy,[(re.search(r'siaRef=([^&]*)',r.get('access_url',''))or[0,'?'])[1]+' ext '+str((re.search(r'extn=([^&]*)',r.get('access_url',''))or[0,'?'])[1]) for r in R if re.search('c4d_19011',r.get('access_url',''))])
print(json.dumps(R[0],indent=0)[:1500])

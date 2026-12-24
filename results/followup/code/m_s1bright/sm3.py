"""SkyMapper DR4 list, all dates on one place are returned per query: ask every STEP days along the path, keep images within STEP/2 days."""
import sys,requests,io,json,warnings; warnings.filterwarnings('ignore'); from orb import *; from astropy.io.votable import parse_single_table; from concurrent.futures import ThreadPoolExecutor
X=np.load(sys.argv[1])['X'][:300]; a,b,st=map(float,sys.argv[2:5]); G=np.arange(a+st/2,b,st); r,d=sky(X[:1],G,'skymapper'); out={}; bad=[]
def one(i):
    mj=G[i]
    for k in range(4):
        try:
            q=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/query',params=dict(POS=f'{r[0,i]:.5f},{d[0,i]:.5f}',SIZE='0.02',FORMAT='image/fits',INTERSECT='CENTER',MJD_START=mj-st/2,MJD_END=mj+st/2,RESPONSEFORMAT='VOTABLE'),timeout=(10,120),headers={'User-Agent':'python-requests'}); t=parse_single_table(io.BytesIO(q.content)).to_table(); return i,[{k:str(z[k]) for k in t.colnames} for z in t]
        except Exception as e: x=str(e)[:80]
    return i,x
with ThreadPoolExecutor(3) as ex:
    for i,L in ex.map(one,range(len(G))):
        if isinstance(L,str): bad.append((float(G[i]),L)); continue
        for z in L:
            if abs(float(z['mjd_obs'])-G[i])<=st/2: out[z['unique_image_id']]=z
json.dump(list(out.values()),open(sys.argv[5],'w'),indent=0); print('asked',len(G),'failed',len(bad),bad[:3],'images',len(out))
for z in sorted(out.values(),key=lambda z:float(z['mjd_obs'])): 
    if z['image_type']=='main': q=region(X,float(z['mjd_obs']),'skymapper') if 0 else None; print(z['unique_image_id'],z['band'],z['exptime'],z['mjd_obs'],z['image_type'])

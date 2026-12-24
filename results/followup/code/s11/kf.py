from env import *
from search import followup as f
import requests,gzip
from astropy.time import Time
for n,x,y in (('peak',973,1831),('AZ60',1038,1441)):
    P=prf.model(11,1,4,x,y); c=np.array(P.shape)//2; pr=P.sum(0); hw=[]
    for q in (P.sum(0),P.sum(1)): h_=q.max()/2; k=np.where(q>h_)[0]; hw.append((k[-1]-k[0]+1)/9)
    print('PRF model width px (x, y, marginal FWHM)',n,np.round(hw,2))
h,S=pickle.load(open(SC/'orbit_g3.pkl','rb')); C=f.Cloud(S,300,-1100,2850,h=8.)
for m in (57850.2,58261.2,58610.3,59320.0,60085.,60815.,61390.):
    ra,de,L,W=C.middle(m); H=ra/15; s='%02d-%02d-%04.1f'%(int(H),int(H*60%60),H*3600%60); a=abs(de); d_='M%02d-%02d-%02d'%(int(a),int(a*60%60),int(a*3600%60))
    for kind,vl in (('a','26'),('c','45')):
        try: j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'mpc-code':'500','obs-time':Time(m,format='mjd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':s,'fov-dec-center':d_,'fov-ra-hwidth':'0.4','fov-dec-hwidth':'0.4','sb-kind':kind,'vmag-lim':vl,'mag-required':'false','two-pass':'true','suppress-first-pass':'true'},timeout=300).json()
        except Exception as e: print(m,kind,'no answer'); continue
        R=j.get('data_second_pass',[]); R=sorted(R,key=lambda x:float(x[5].replace('E','e'))); C0=C.middle(m+1); v=((C0[0]-ra)*np.cos(np.radians(de))*150,(C0[1]-de)*150)
        near=[(x[0].strip(),float(x[5]),x[6],round(float(x[7])),round(float(x[8]))) for x in R if np.hypot(float(x[7])-v[0],float(x[8])-v[1])<6]; print(m,round(ra,3),round(de,3),kind,len(R),'speed "/h',np.round(v,1),'nearest',[(x[0].strip(),x[5]) for x in R[:1]],'similar speed',near[:3],flush=True)
D_='';n=0;hit=[]
pole=lambda i,o:np.array([np.sin(i)*np.sin(o),-np.sin(i)*np.cos(o),np.cos(i)]); p0=pole(np.radians(151.405),np.radians(70.333))
with gzip.open(known.CACHE/'MPCORB.DAT.gz','rt',encoding='latin1') as fh:
    for l in fh:
        try: w,O,i,e,a=[float(l[p:q]) for p,q in ((37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if i<100: continue
        n+=1; an=np.degrees(np.arccos(np.clip(pole(np.radians(i),np.radians(O))@p0,-1,1)))
        if an<8: hit.append((round(an,1),l[166:194].strip() or l[:7],a,e,i,O,w,'q',round(a*(1-e),1)))
print('MPCORB i>100:',n,'planes within 8 deg',sorted(hit)[:8])
sup=json.load(open(SC.parent/'sd/supp.json')); print('supplement',len(sup),[(r['name'],r['a'],r['e'],r['i'],r['node']) for r in sup if None not in (r['i'],r['node']) and np.degrees(np.arccos(np.clip(pole(np.radians(r['i']),np.radians(r['node']))@p0,-1,1)))<8])

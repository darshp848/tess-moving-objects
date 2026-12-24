from env import *
import archives as A,csv,io,requests,time,re
from astropy.time import Time
h,S=pickle.load(open(SC/'orbit_g3.pkl','rb'))
from search import followup as f
C=f.Cloud(S,300,-2900,2850,h=8.); mj0=C.T0-2400000.5; seen={}
k=np.argmin(np.abs(S['el']['e']-.9988)); H=S['helio'][k]; O=orbit.Orbits(S['bary'][k:k+1],S['jd'][k:k+1],C.T0-3000,C.T0+2860,h=4.)
ce,se=np.cos(known.EPS),np.sin(known.EPS); R=np.array([[1,0,0],[0,ce,se],[0,-se,ce]])
for lo in range(-2800,2800,400):
    jd=C.T0+lo+200; P=O.at(jd)[:,0]; V=(O.at(jd+.5)-O.at(jd-.5))[:,0]; s,sv=known.sun_state(jd); r=R@(P-s[0]); v=R@(V-sv[0]); e=np.cross(v,np.cross(r,v))/known.GMS-r/np.linalg.norm(r); ee=np.linalg.norm(e); a=1/(2/np.linalg.norm(r)-v@v/known.GMS); el=orbit.elements((P-s[0])[None],(V-sv[0])[None])
    if ee>=1: print('e>1 at',lo); continue
    E=np.arctan2((r@v)/np.sqrt(known.GMS*a)/ee,(1-np.linalg.norm(r)/a)/ee); M=np.degrees(E-ee*np.sin(E))%360; fm=lambda m:Time(m,format='mjd').to_datetime().strftime('%Y %m %d')
    p=dict(lang='en',search='orbel',epoch=f'{jd:.5f}',a=f'{a:.5f}',e=f'{ee:.9f}',i=f"{el['i'][0]:.6f}",longi=f"{el['node'][0]:.6f}",peri=f"{el['peri'][0]:.6f}",anom=f'{M:.8f}',epoch1=fm(mj0+lo),epoch2=fm(mj0+lo+400),eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    for t in range(4):
        try:
            s_=requests.get(A.SSOIS,p,timeout=100).text
            if s_.startswith('Image'): break
        except requests.RequestException: s_=''
        time.sleep(3)
    else: print('no answer',lo,s_[:80]); continue
    n=0
    for x in csv.DictReader(io.StringIO(s_),delimiter='\t'):
        T=x['Telescope/Instrument']; im=x['Image'].split()[0]
        if 'TESS' in T or 'NEOS' in T: continue
        m=float(x['MJD']); ra,de,L,W=C.middle(m); d=np.hypot((float(x['Object_RA'])-ra)*np.cos(np.radians(de)),float(x['Object_Dec'])-de)*3600; key=(T,re.sub(r'_(ori|oki|ooi|opi|ood|osi|osj|oow|oou|ooj|oij|ohi).*','',im)); 
        if key not in seen: seen[key]=1; n+=1; print(T,key[1],round(m,5),round(m-mj0),x['Filter'],x['Exptime'],'place',round(ra,5),round(de,5),'region',round(L*60),round(W*60,1),'SSOIS elements off',round(d,1),flush=True)

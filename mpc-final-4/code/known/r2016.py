import gzip,json,csv,numpy as np,core,ours,screen_orb as so
D=core.DL; N={}
for l in gzip.open(D/'mpc/NumberedMPs.txt.gz','rt',encoding='latin1'):
    N[l[:9].strip(' ()')]=l.rstrip('\n')
s0=[l for l in N.values() if '2016 09 0' in l]; print(len(N),s0[:3]); W=[l for l in s0 if 'Tololo' in l or 'DECam' in l or 'W84' in l]; print('numbered, found 1-9 Sep 2016 at Tololo:',len(W)); print('\n'.join(W[:12]))
nums={l[:9].strip(' ()') for l in W}
R={}; p=json.load(open(D/'pos.json'))['A35']['positions'][0]; Z=set(json.load(open(D/'w84near.json')))
for f in ('MPCORB.DAT.gz','DAILY.DAT'):
    for l in (gzip.open(D/'mpc'/f,'rt',encoding='latin1') if f.endswith('gz') else open(D/'mpc'/f,encoding='latin1')):
        if len(l)<160: continue
        nm=l[166:194].strip(); k=l[:7]
        try: e,a,n=float(l[70:79]),float(l[92:103]),float(l[80:91]); ep=so.ej(l[20:25]); m=(float(l[26:35])+180)%360-180
        except (ValueError,KeyError): continue
        num=nm.split(')')[0].strip('( ') if nm[0:1]=='(' else ''
        if '2016 Q' in nm or '2016 R' in nm or a>15 or k in Z or num in nums: R[k]=(nm,a*(1-e),e,float(l[59:68]),float(l[48:57]),float(l[37:46]),ep-m/n,ep,a,l[105],l[117:136].strip(),l[8:13],num in nums,k in Z)
L=list(R.values()); q,e,i,om,w,tp,ep=np.array([l[1:8] for l in L],float).T; out={}
for d,stn,ra,de in ((p['utc_mid'],'W84',p['ra_deg'],p['dec_deg']),):
    j0=ours.iso(d); jj=np.array([j0,j0+1/24]); ob=core.ground(jj,stn); T=np.full((len(L),3),np.nan); T[:,:2]=core.utc2tdb(jj); OB=np.full((len(L),3,3),np.nan); OB[:,:2]=ob
    U,_=so.places(q,e,*map(np.radians,(i,om,w)),tp,ep,T,OB,so.Q,core.P,core.MASS,core.TG); u=core.unit(ra,de); F=core.frame(u); y=np.degrees(2*np.arcsin(np.clip(np.linalg.norm(U[:,0]-u,axis=1)/2,0,1))); y=np.where(np.isfinite(y),y,999); v=(U[:,1]-U[:,0])@F[:2].T*core.AS
    rec=lambda k:dict(name=L[k][0],a=round(L[k][8],2),i=round(i[k],1),sep_deg=round(float(y[k]),3),motion=[round(float(x),1) for x in v[k]],arc=L[k][10],U=L[k][9],H=L[k][11])
    o=np.argsort(y)
    A=[k for k in o if '2016 Q' in L[k][0] or '2016 R' in L[k][0]]; B=[k for k in o if L[k][8]>15]; C=[k for k in o if L[k][12] or L[k][13]]
    slow=[k for k in A if np.hypot(*(v[k]-[-3.82,-1.16]))<1.5]
    for nm,z in (('2016 Q/R designations',A),('a>15 au',B),('seen at W84 1-5 Sep 2016 or numbered from there',C),('2016 Q/R with motion like ours',slow)):
        print('==',nm,len(z)); out[nm]=dict(n=len(z),nearest=[rec(k) for k in z[:6]]); [print('  ',x) for x in out[nm]['nearest']]
json.dump(out,open(D/'r2016.json','w'),indent=1)

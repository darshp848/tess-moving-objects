"""The same asteroid test on the two raw chips of 3 March 2016, for bodies on the chip itself."""
from ast5 import *
IM=json.load(open(f.D+'../a5_vr_images.json'))['images']; rows=None; out=[]
for n in('c4d_160303_024959','c4d_160303_025255'):
    F=load(IM[n]['id']); F.align(110.057626,7.908874); P,o,sn,r=build(F); c=[float(v) for v in F.sky(1023,2047)]
    if rows is None: j=ident(c[0],c[1],F.mid,.17,21.8); rows=[x for k in j if k.startswith('data') for x in j[k]]; print(len(rows),[(x[0],x[6]) for x in rows])
    R=tierows(F,P,o,sn,r,gaia(F,110.057626,7.908874))
    for x in rows:
        if not x[0].strip().split()[0].isdigit(): continue
        E=hor(x[0].strip().split()[0],F.mid); a,b=map(float,F.pix(E['ra'],E['dec']))
        if not(30<a<2015 and 30<b<4060): print(x[0],'off chip %.0f %.0f'%(a,b)); continue
        s=seek(F,P,a,b,1.); q=fit(F,P,s[1],s[2],3.,rad=3*F.f); T=tie(R,q[0],q[1]); rr,dd=map(float,F.sky(q[0],q[1])); cd=np.cos(np.radians(dd)); dE=(rr-E['ra'])*cd*3600+T['dE']; dN=(dd-E['dec'])*3600+T['dN']; v=np.hypot(E['dra'],E['ddec']); er=np.hypot(.02,np.hypot(q[4],q[5])/1.41*PIX); al=(dE*E['dra']+dN*E['ddec'])/v; rec=dict(image=n,body=x[0].strip(),V=E['V'],rate=v,dE=dE,dN=dN,along=al,sn=q[2]/q[3],err=er,s3=E['s3'],dt_s=al/v*3600,detect_s=3*er/v*3600); out.append(rec); print({k:(round(float(z),3) if isinstance(z,float) else z) for k,z in rec.items()},flush=True)
json.dump(out,open(S5+'ast16.json','w'),indent=1)

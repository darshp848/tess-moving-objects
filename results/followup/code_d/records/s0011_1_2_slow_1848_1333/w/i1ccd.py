from common import *
C,S=cloud(3000,100,140,h=2.); CC=json.load(open(D+'centres.json')); LY=json.load(open(D+'layout.json')); K='c4d_190908_001759'; a0,b0,mj,ex=CC[K][:4]; a,b=known.unit2sky(C.at(mj+ex/2/86400,'decam')); x,y=(a-a0)*np.cos(np.radians(b0)),b-b0; O=[]
for c,(u,w) in LY.items():
    m=(abs(x-u)<.2626*2030/3600)&(abs(y-w)<.2626*1010/3600)
    if m.mean()>.001: print('CCD',c,'share',round(float(m.mean()),3),'RA',np.percentile(a[m],[0,50,100]).round(3),'Dec',np.percentile(b[m],[0,50,100]).round(3)); O.append((c,np.median(a[m]),np.median(b[m]),a[m].min(),a[m].max(),b[m].min(),b[m].max()))
json.dump([[float(v) for v in o] for o in O],open(D+'i1ccd.json','w')); s={}
for o in O:
    for ra,de in ((o[1],o[2]),(o[3],o[2]),(o[4],o[2])):
        try:
            for c,r in f.legacy_at(ra,de,'ls-dr11'): s.setdefault(r,set()).add(c)
        except Exception as e: print(str(e)[:80])
for k,v in s.items(): print(k,sorted(v))

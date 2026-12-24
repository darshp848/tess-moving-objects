"""Rule 1: isolated tracklets along the cloud, with shifted clouds as control. Observations near the path are cached first."""
from common import *; import gzip,datetime; from scipy.spatial import cKDTree
C,S=cloud(3000,-2900,2800,8.); m0=C.T0-2400000.5; days=np.arange(-2880,2790,10.); G=[C.middle(m0+d) for d in days]; c=np.array([known.sky2unit(a,b) for a,b,_,_ in G]); rad=np.array([g[2]/60/2 for g in G])+14; D0=datetime.date(1858,11,17); dc={}; O=[]
fn=D+'itf_near.pkl'
if not os.path.exists(fn):
    with gzip.open('/home/user/data/mpc/itf.txt.gz','rt',encoding='latin1') as fh:
        for l in fh:
            k=l[15:25]; j=dc.get(k)
            if j is None:
                try: j=(datetime.date(int(k[:4]),int(k[5:7]),int(k[8:10]))-D0).days
                except ValueError: j=-1
                dc[k]=j
            d=j-m0
            if j<0 or not -2870<d<2780 or l[44]!='-': continue
            try: h_=int(l[32:34]); de=-int(l[45:47])
            except ValueError: continue
            q=int((d+2880)//10); 
            if de<-65 or de>-15 or abs(h_*15+7.5-G[q][0])>rad[q]*1.6+8: continue
            try: t=j+float('0'+l[25:32].strip()); ra=15*(h_+int(l[35:37])/60+float(l[38:44])/3600); dd=de-int(l[48:50])/60-float(l[51:56])/3600
            except ValueError: continue
            if known.sky2unit(ra,dd)@c[q]<np.cos(np.radians(min(rad[q],60))): continue
            try: mg=float(l[65:70])
            except ValueError: mg=np.nan
            O.append((t,ra,dd,mg,l[70],l[77:80],l[5:12].strip()))
    pickle.dump(O,open(fn,'wb'))
O=pickle.load(open(fn,'rb')); print('observations near the path',len(O),'slow ones are counted below')
T={}
for o in O: T.setdefault((o[6],o[5]),[]).append(o)
K=[]
for k,v in T.items():
    v=sorted(v); t=np.array([x[0] for x in v]); ra=np.array([x[1] for x in v]); de=np.array([x[2] for x in v]); c0=np.cos(np.radians(de.mean()))
    if len(v)<2 or np.ptp(t)<.004 or np.ptp(t)>3: continue
    tm=t.mean(); vx=np.polyfit(t-tm,ra*c0*3600,1)[0]; vy=np.polyfit(t-tm,de*3600,1)[0]; K.append((tm,ra.mean(),de.mean(),vx,vy,np.ptp(t),np.nanmedian([x[3] for x in v]) if any(np.isfinite(x[3]) for x in v) else np.nan,v[0][4],k[1],k[0],len(v)))
print('tracklets with speed',len(K)); bn={}
if 'control' in sys.argv:            # made-up tracklets on fresh orbits (not in the cloud used for the search), 4 points in 1 hour, 0.3 arcsec errors
    g=np.random.default_rng(7); C2=f.Cloud(S,400,-2900,2800,seed=99,h=8.); real=len(K); K=[]
    for z in range(400):
        t=m0+g.uniform(-2800,2700); a,b=known.unit2sky(C2.at(t-.02)[:,z:z+1]); a2,b2=known.unit2sky(C2.at(t+.02)[:,z:z+1]); c0=np.cos(np.radians(b[0])); K.append((t,(a[0]+a2[0])/2,(b[0]+b2[0])/2,(a2[0]-a[0])*c0*3600/.04+g.normal(0,8),(b2[0]-b[0])*3600/.04+g.normal(0,8),.04,22.,'V','XXX','c%d'%z,4))

for q in K: bn.setdefault(round(q[0]*4)/4,[]).append(q)
sp=np.array([np.hypot(q[3],q[4]) for q in K]); print('speed below 60, 150, 300 arcsec/day:',[(sp<v).sum() for v in (60,150,300)]); rng=np.random.default_rng(2); SH=[(0.,0.)]
while len(SH)<41:
    a=rng.uniform(0,2*np.pi); r=rng.uniform(2,6); SH.append((r*np.cos(a),r*np.sin(a)))
cnt=np.zeros(41,int); hit=[]
for tq,qs in sorted(bn.items()):
    U,U2=C.at(tq-.25),C.at(tq+.25); a,b=known.unit2sky(U); a2,b2=known.unit2sky(U2); am,bm=np.median(a),np.median(b); cb=np.cos(np.radians(bm)); X=np.c_[(a-am)*cb,b-bm]*3600; X2=np.c_[(a2-am)*cb,b2-bm]*3600; V=(X2-X)*2; X=(X+X2)/2; tr=cKDTree(X); nn=np.median(tr.query(X,k=2)[0][:,1])
    for q in qs:
        y=np.array([(q[1]-am)*cb,q[2]-bm])*3600; y0=y-np.array([V[:,0].mean(),V[:,1].mean()])*(q[0]-tq); vt=max(25,3*.4*1.4/q[5]) 
        for s,sh in enumerate(SH):
            w=tr.query_ball_point(y0-np.array(sh)*3600,max(60,3*nn))
            if not w: continue
            dv=np.hypot(V[w,0]-q[3],V[w,1]-q[4]).min()
            if dv<vt and (np.isnan(q[6]) or 20.8<=q[6]<=23.4): cnt[s]+=1; 
            if s==0 and dv<vt: hit.append((round(q[0]-m0,2),q[9],q[8],q[6],q[7],'%.4f %.4f'%(q[1],q[2]),'speed',round(q[3]),round(q[4]),'miss',round(dv),'span h',round(q[5]*24,2),q[10],'limit "',round(max(60,3*nn))))
print('matches: target',cnt[0],'shifted mean',cnt[1:].mean(),'list',sorted(cnt[1:].tolist()))
if 'control' in sys.argv: print('made-up tracklets found',len(hit),'of 400; within 400 days',sum(abs(h[0])<400 for h in hit),'of',sum(abs(q[0]-m0)<400 for q in K)); sys.exit()
for h in hit: print(*h)

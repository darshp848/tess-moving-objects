"""s21_zlist.py CLOUD DAY0 DAY1 STEP OUT: ZTF exposures from the IRSA image search at the middle of the cloud. Lists only."""
import s48_orbL as orb,sys,csv,io,json,requests,time,numpy as np; from concurrent.futures import ThreadPoolExecutor
P=np.load(orb.W+sys.argv[1])[:400]; a,b,st=map(float,sys.argv[2:5]); mj0=orb.T0-2400000.5; out={}; bad=[]
T=np.arange(a+st/2,b,st); S=orb.sky(P,[orb.obs(mj0+d,'ztf') for d in T]); M=np.median(S,2)
def one(i):
    for k in range(8):
        try:
            r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{M[i,0]:.5f},{M[i,1]:.5f}',ct='csv'),timeout=(10,60))
            if r.ok and 'obsjd' in r.text: return i,[x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd'])-2400000.5-mj0-T[i])<=st/2+.01]
            if r.ok and i==0: print(r.text[:200])
        except requests.RequestException: pass
        time.sleep(2+k)
    return i,None
with ThreadPoolExecutor(4) as ex:
    for i,L in ex.map(one,range(len(T))):
        if L is None: bad.append(T[i]); continue
        for x in L:
            j=float(x['obsjd'])-2400000.5; im=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"
            out[im]=dict(archive='ztf',image=im,mjd=j,day=j-mj0,filt=x['filtercode'],exptime=float(x['exptime']),maglim=float(x['maglimit']),seeing=float(x['seeing']),info=int(x['infobits']),sd=float(max(S[i].std(1))*3600))
R=sorted(out.values(),key=lambda r:r['mjd']); json.dump(R,open(orb.W+sys.argv[5],'w')); print(len(R),'images, no answer for days',bad)
for lo in np.arange(a,b,st): q=[r for r in R if lo<=r['day']<lo+st]; print('%.0f'%lo,len(q),{f:sum(r['filt']==f for r in q) for f in ('zg','zr','zi')},'median limit %.2f'%np.median([r['maglim'] for r in q] or [0]),'flagged',sum(r['info']>=33554432 for r in q))

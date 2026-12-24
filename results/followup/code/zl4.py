import pickle,json,sys,numpy as np,time,requests,csv,io; sys.path.insert(0,'/home/user/tess-moving-objects')
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
from search import followup as f
from concurrent.futures import ThreadPoolExecutor
h,P=pickle.load(open(S+'j4b.pkl','rb')); C=f.Cloud(P,400,-600,1900,h=8.); mj0=C.T0-2400000.5
D=[d for d in np.arange(-560,1840,8.) if (lambda p:np.cos(np.radians(p))>-1)(0)]; pos=[]
from search import known
for d in D:
    ra,de,L,W=C.middle(mj0+d); s=known.sun_state(C.T0+d)[0][0]-known.eph()[0,3].compute(C.T0+d)/known.AU; el=np.degrees(np.arccos(known.sky2unit(ra,de)@s/np.linalg.norm(s)))
    if el>75: pos.append((d,ra,de))
print(len(pos),flush=True)
def one(a):
    d,ra,de=a
    for k in range(8):
        try:
            r=requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',params=dict(POS=f'{ra:.5f},{de:.5f}',ct='csv'),timeout=(10,60))
            if r.ok and 'obsjd' in r.text: return d,[x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd'])-2400000.5-mj0-d)<=4.01 and int(x['infobits'])<33554432]
        except requests.RequestException: pass
        time.sleep(2+k)
    return d,None
out={}; bad=[]
with ThreadPoolExecutor(5) as ex:
    for i,(d,L) in enumerate(ex.map(one,pos)):
        if L is None: bad.append(d); continue
        for x in L: j=float(x['obsjd'])-2400000.5; im=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im]=dict(archive='ztf',image=im,mjd=j,day=j-mj0,filt=x['filtercode'],exptime=float(x['exptime']),maglim=float(x['maglimit']))
        if i%10==0: print(i,len(out),flush=True); json.dump(sorted(out.values(),key=lambda r:r['mjd']),open(S+'p4_ztf.json','w'))
json.dump(sorted(out.values(),key=lambda r:r['mjd']),open(S+'p4_ztf.json','w')); print('done',len(out),'no answer',bad)

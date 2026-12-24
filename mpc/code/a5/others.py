"""Other nights at the sky place of each claimed exposure: crop of 1001 px around the place (image, dq, iv, header) is kept, the full chip is deleted unless it is a claimed one."""
import sys,json,os,numpy as np,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); import fetch as f
from astropy.io import fits; from concurrent.futures import ThreadPoolExecutor as T
O='/tmp/claude-0/-home-user-tess-moving-objects/9f1c2d28-8160-5fbe-9d25-ed8c7c040e80/scratchpad/a5/oth/'; os.makedirs(O,exist_ok=True)
C=json.load(open(f.D+'../claimed.json')); keep={e['image'] for k in('A5','A11','A24') for e in C[k]}; J={}
C['A5']+=[dict(image=k,ra=v['ra'],dec=v['dec']) for k,v in json.load(open(f.D+'../a5_vr_images.json'))['images'].items()]
for o in C['A5']:
    try: f.ps1(o['ra'],o['dec'])
    except Exception as e: print('ps1',o['image'],repr(e)[:100],flush=True)
    for e in f.list_exposures(o['ra'],o['dec']):
        if not o['image'][4:10]==e['name'][4:10]: J.setdefault(e['id'],[e,[]])[1].append((o['image'],e['x'],e['y']))
H=500
def one(a):
    i,(e,pl)=a; todo=[p for p in pl if not os.path.exists(O+f'{p[0]}__{e["name"]}.npz')]
    if not todo: return
    try:
        had=os.path.exists(f.D+i+'_image.fits'); fs=f.ccd(e['lay'],i); h=fits.open(fs[0]); A=[h[-1].data]+[fits.open(q)[-1].data for q in fs[1:]]
        for im,x,y in todo:
            x0,y0=max(0,x-H),max(0,y-H); s=np.s_[y0:y+H+1,x0:x+H+1]; np.savez(O+f'{im}__{e["name"]}.npz',a=A[0][s].astype('f4'),dq=A[1][s].astype('i4'),iv=A[2][s].astype('f4'),x0=x0,y0=y0,h0=h[0].header.tostring(),h1=h[-1].header.tostring(),e=json.dumps(e))
        if not had and e['name'] not in keep: [os.remove(q) for q in fs]
        print(i,e['name'],e['filt'],len(todo),flush=True)
    except Exception as x: print('FAIL',i,repr(x)[:150],flush=True)
print(len(J),'chips',flush=True)
with T(3) as x: list(x.map(one,sorted(J.items())))
print('done')

# fetch science CCDs and same-band other-night CCDs, keep only cutouts
import glob,json,re,gzip,io,os,sys,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
from net import get
os.makedirs('cut',exist_ok=True)
L=json.load(open('lists.json')); H=520; NT=6
def polyfit(w,x0,y0,ra0,de0):
    g=np.linspace(-H,H,15); X,Y=np.meshgrid(g,g); r,d=w.all_pix2world(X.ravel()+x0,Y.ravel()+y0,0)
    c=np.cos(np.radians(de0)); u=(r-ra0)*c*3600; v=(d-de0)*3600
    T=lambda a,b:np.stack([a**i*b**j for i in range(5) for j in range(5-i)],1)
    s=float(H); f=np.linalg.lstsq(T(X.ravel()/s,Y.ravel()/s),np.stack([u,v],1),rcond=None)[0]
    res=np.abs(T(X.ravel()/s,Y.ravel()/s)@f-np.stack([u,v],1)).max()
    return f,res
def one(job):
    key,ccd,name,ra0,de0=job; f=f'cut/{key}__{ccd}.npz'
    if os.path.exists(f): return
    try:
        b=get('https://www.legacysurvey.org/viewer/image-data/'+L[key]['layer']+'/'+ccd,timeout=120).content
        if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
        h=fits.open(io.BytesIO(b)); p=h[0].header; a=h[-1].data; w=WCS(h[-1].header)
        x,y=[int(round(float(q))) for q in w.all_world2pix(ra0,de0,0)]
        out=np.full((2*H+1,2*H+1),np.nan,np.float32)
        ya,yb=max(0,y-H),min(a.shape[0],y+H+1); xa,xb=max(0,x-H),min(a.shape[1],x+H+1)
        if ya<yb and xa<xb: out[ya-(y-H):yb-(y-H),xa-(x-H):xb-(x-H)]=a[ya:yb,xa:xb]
        out[out==0]=np.nan; P,res=polyfit(w,x,y,ra0,de0)
        np.savez(f,im=out,P=P,ra0=ra0,de0=de0,name=name,ccd=ccd,filt=str(p.get('FILTER','')),exptime=float(p.get('EXPTIME',0)),mjd=float(p.get('MJD-OBS',0)),zpt=float(p.get('MAGZPT',p.get('MAGZERO',0)) or 0),fwhm=float(h[-1].header.get('FWHM',0) or 0),wres=res)
        print('ok',key,ccd,name,p.get('FILTER'),p.get('EXPTIME'),'finite %.2f'%np.isfinite(out).mean(),'wres %.4f'%res,'fwhm',h[-1].header.get('FWHM'),flush=True); h.close(); del a,b
    except Exception as e: print('FAIL',key,ccd,repr(e)[:200],flush=True)
jobs=[];later=[]
for k,q in L.items():
    t=open(f'exp_{k}.html').read(); band={}
    for m in re.finditer(r'>decam (\w+) (\d+) (\w+)</a>, ([\d.]+) sec',t): band[f'decam-{m[2]}-{m[3]}']=(m[1],float(m[4]))
    me=[l for l in q['L'] if l[1]==k][0]; b=band[me[0]][0]
    jobs.append((k,me[0],k,q['ra'],q['de']))
    o=[l for l in q['L'] if band[l[0]][0]==b and l[1][4:10]!=k[4:10]]
    if len({l[1][4:10] for l in o})<2: o+=[l for l in q['L'] if band[l[0]][0]!=b and band[l[0]][0] in 'griz' and l[1][4:10]!=k[4:10]]; print('   too few in band: other bands added',len(o))
    o.sort(key=lambda l:(band[l[0]][0]!=b,-band[l[0]][1])); seen=[]; 
    print(k,b,band[me[0]][1],'same band other nights',len(o),[(l[1],band[l[0]][1]) for l in o][:12])
    later+= [(i,(k,l[0],l[1],q['ra'],q['de'])) for i,l in enumerate(o[:NT])]
by={}
for j in jobs+[z[1] for z in later]: by.setdefault(j[0],[]).append(j)
C=slice(272,769)
for k,q in L.items():
    with ThreadPoolExecutor(2) as ex: list(ex.map(one,by[k]))
    fin={}; have=set()
    for f in glob.glob(f'cut/{k}__*.npz'):
        z=np.load(f); have.add(str(z['ccd'])); fin.setdefault(str(z['name']),[]).append(np.isfinite(z['im'][C,C]).mean())
    need={n for n,v in fin.items() if sum(v)<(.98 if n==k else .6)}; new={}
    if need:
        for a,b in((-1,-1),(-1,1),(1,-1),(1,1)):
            ra=q['ra']+a*60/3600/np.cos(np.radians(q['de'])); de=q['de']+b*60/3600
            t=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=q['layer'])).text
            for c,n in re.findall(r'/viewer/ccd/[\w-]+/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t):
                if n in need and c not in have: new[c]=n
        with ThreadPoolExecutor(2) as ex: list(ex.map(one,[(k,c,n,q['ra'],q['de']) for c,n in new.items()]))
    open(f'ready_{k}','w').write(f'{len(by[k])} {len(new)}'); print('READY',k,len(by[k]),'new',len(new),flush=True)
print('DONE')

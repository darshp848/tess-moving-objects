# Tie each night to Gaia DR3 moved to the epoch of the night. VizieR I/355/gaiadr3, at most 2 requests at once.
import sys, os, json, glob, subprocess, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from lib import *
G='/tmp/claude-0/s/710951617327/scratchpad/chk/gaia/'
def query(ra,dec,rad=6.5):
    fn=f'{G}{ra:.3f}_{dec:.3f}.csv'
    if not os.path.exists(fn):
        q=("SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(%.5f,%.5f,%.4f))"%(ra,dec,rad/60))
        for k in range(4):
            r=subprocess.run(['curl','-s','-m','60','-A','research-client/1.0','--get','--data-urlencode','REQUEST=doQuery','--data-urlencode','LANG=ADQL',
                              '--data-urlencode','FORMAT=csv','--data-urlencode','QUERY='+q,'https://gea.esac.esa.int/tap-server/tap/sync'],capture_output=True)
            if r.returncode==0 and r.stdout.startswith(b'ra'): open(fn,'wb').write(r.stdout); break
            time.sleep(3*(k+1))
        else: return None
    rows=[]
    for l in open(fn).read().splitlines()[1:]:
        p=l.split(',')
        rows.append([float(x) if x.strip() else np.nan for x in p[:5]])
    return np.array(rows).reshape(-1,5)
def tie(fn):
    o=json.load(open(fn))
    if 'error' in o or o['at_pred']['nuse']==0 and not o['peaks']: return
    w=o['warps'][0]; st=np.array(w['stars']).reshape(-1,4)
    if len(st)<3: return
    ra0,de0=np.median(st[:,0]),np.median(st[:,1])
    g=query(float(ra0),float(de0))
    res=dict(n_gaia=0)
    if g is not None and len(g):
        yr=(w['jd']-2457389.0)/365.25   # years from 2016.0
        pmra=np.nan_to_num(g[:,2]); pmde=np.nan_to_num(g[:,3]); has=np.isfinite(g[:,2])
        gde=g[:,1]+pmde*yr/3.6e6; gra=g[:,0]+pmra*yr/3.6e6/np.cos(np.radians(g[:,1]))
        per=[]
        for wi in o['warps']:
            s=np.array(wi['stars']).reshape(-1,4); dE=[];dN=[];dm=[]
            for ra,de,amp,fw in s:
                d=np.hypot((gra-ra)*np.cos(np.radians(de)),gde-de)*3600; k=int(np.argmin(d))
                if d[k]<1.0 and has[k]:
                    dE.append((ra-gra[k])*np.cos(np.radians(de))*3600); dN.append((de-gde[k])*3600)
                    dm.append((wi['zp']-2.5*np.log10(max(amp*2*np.pi*(fw/2.3548)**2,1e-9)), g[k,4]))
            if len(dE)>=3:
                dE=np.array(dE);dN=np.array(dN); mE,mN=np.median(dE),np.median(dN)
                sE=1.4826*np.median(np.abs(dE-mE)); sN=1.4826*np.median(np.abs(dN-mN)); n=len(dE)
                dm=np.array(dm); sl=np.polyfit(dm[:,1],dm[:,0]-dm[:,1],1) if n>=6 else [np.nan,np.nan]
                per.append(dict(n=n,dE=float(mE),dN=float(mN),eE=float(1.2533*sE/np.sqrt(n)),eN=float(1.2533*sN/np.sqrt(n)),scatE=float(sE),scatN=float(sN),
                                inst_minus_G_med=float(np.median(dm[:,0]-dm[:,1])),lin_slope=float(sl[0]),Grange=[float(dm[:,1].min()),float(dm[:,1].max())]))
            else: per.append(dict(n=len(dE)))
        res=dict(n_gaia=int(len(g)),per_warp=per)
    json.dump(res,open(WORK+f"{o['object']}_{o['night']}_gaia.json",'w'))
    p=res.get('per_warp',[{}])[0]
    print(o['object'],o['night'],res['n_gaia'],p.get('n'),'dE %.3f dN %.3f e %.3f %.3f slope %.3f m-G %.2f'%(p.get('dE',9),p.get('dN',9),p.get('eE',9),p.get('eN',9),p.get('lin_slope',9),p.get('inst_minus_G_med',9)),flush=True)
if __name__=='__main__':
    os.makedirs(G,exist_ok=True)
    fns=sorted(glob.glob(WORK+'p4_5????.json')+glob.glob(WORK+'s17_5????.json'))
    with ThreadPoolExecutor(2) as ex: list(ex.map(tie,fns))

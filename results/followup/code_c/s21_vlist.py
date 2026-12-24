"""s21_vlist.py CHAIN DAY0 DAY1 STEP OUT LAYER: Legacy Surveys viewer exposures (Bok 90prime, Mosaic-3, DECam) that hold the predicted place at their own time.
MJD and exposure time are those of the viewer page. Lists only."""
import s21_orb as orb,sys,re,json,numpy as np,archives as A; from concurrent.futures import ThreadPoolExecutor
def lst(ra,de,LAY='ls-dr9-north'):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=LAY)).text; out={}
    for m in re.finditer(r'/viewer/ccd/[\w-]+/((?:90prime|mosaic|decam)-\d+-\w+)\.xhtml[^>]*>\s*\w+ (\w+) \d+ \w+\s*</a>,\s*([\d.]+) sec.*?((?:ksb|k4m|c4d)_\d{6}_\d{6}).*?= MJD ([\d.]+)',t,re.S): out[m.group(4)]=(m.group(1),m.group(2),float(m.group(3)),float(m.group(5)))
    return out
def main(chain,d0,d1,st,out,LAY):
    ch=np.load(orb.W+chain); C=ch[::max(1,len(ch)//200)]; M0=orb.T0-2400000.5; T=np.arange(M0+d0,M0+d1,st); S=np.median(orb.sky(C[:40],[orb.obs(t,'geo') for t in T]),2); near={}; bad=0
    def g(i):
        try: return i,lst(*S[i],LAY)
        except Exception as x: return i,None
    with ThreadPoolExecutor(5) as ex:
        for i,L in ex.map(g,range(len(T))):
            if L is None: bad+=1; continue
            for k,v in L.items():
                if abs(v[3]-T[i])<=st+1: near[k]=v
    R=[]
    for k,v in sorted(near.items(),key=lambda x:x[1][3]):
        mj=v[3]+v[2]/172800; s=orb.sky(C,[orb.obs(mj,'kpno' if k[0]=='k' else 'decam')])[0]; m=np.median(s,1); h=lst(*m,LAY).get(k); X=np.stack([(s[0]-m[0])*np.cos(np.radians(m[1])),s[1]-m[1]])*3600; V=np.cov(X)
        if h: R.append(dict(image=k,ccd=h[0],band=v[1],exptime=v[2],mjd=mj,ra=float(m[0]),dec=float(m[1]),cov=[V[0,0],V[0,1],V[1,1]])); print(k,h[0],v[1],v[2],'mid %.6f'%mj,'%.6f %.6f'%tuple(m),'sd %.1f %.1f'%(V[0,0]**.5,V[1,1]**.5),flush=True)
    json.dump(R,open(orb.W+out,'w')); print(LAY,'queries',len(T),'failed',bad,'near in time',len(near),'hold the place',len(R))
if __name__=='__main__': a=sys.argv; main(a[1],float(a[2]),float(a[3]),float(a[4]),a[5],a[6])

"""Sources inside a region that the first run could not test (fewer than two other nights cover them): ask the list at each source and use every other night there."""
import sys,json; from orb import *; from dlook import *; pn=sys.argv[1]
J={q['image']:q for q in json.load(open(D+f'out/pred_{pn}.json'))}
for im in sys.argv[2:]:
    CAT.clear(); r=json.load(open(D+f'out/dl_{im}.json')); q=J[im]; iv=np.linalg.inv(np.array(q['cov'])); cd=np.cos(np.radians(q['dec'])); b=q['band']; tot=0; un=0; res=[]; first=[]
    for c in r['chips']:
        k=cat(c); z=zpc(c,q['ra'],q['dec'],b)
        if z is None: print(im,c,'no zero point'); continue
        oc=set()
        for p in k['P']:
            m=z['zp']-2.5*np.log10(p['flux']); e,n=det.off(p['ra'],p['dec'],q['ra'],q['dec']); chi=np.array([e,n])@iv@np.array([e,n])
            if chi>=5.99 or not WIN[b][0]-.3<=m<=WIN[b][1]+1: continue
            tot+=1; own=seen(c,p['ra'],p['dec']); L=[(c2,e2) for c2,e2 in dec.exps(p['ra'],p['dec']) if e2[:10]!=im[:10]] if own is None or not any(abs(p['ra']-x['ra'])<1e-4 for x in r['cands']) else []
            if own is None: un+=1; first.append((round(float(e)),round(float(n)),round(float(m),2),'next to a bad pixel or edge')); continue
            if not L: continue
            v=[]; 
            for c2,e2 in L:
                if c2 not in CAT and len(CAT)>24: 
                    for x in list(CAT)[2:14]: CAT.pop(x)
                s=seen(c2,p['ra'],p['dec'])
                if s is not None: v.append((e2,round(s,1)))
                if len(v)>=2 and max(x[1] for x in v)>=3.5: break
                if len(v)>=1 and v[-1][1]>=8: break
            if not v or max(x[1] for x in v)<3.5: res.append((round(float(p['ra']),5),round(float(p['dec']),5),round(float(e),1),round(float(n),1),b,round(float(m),2),'S/N %.0f'%p['sn'],'w %.2f'%(p['m2']/z['m2']),v))
    print(im,'sources in the region',tot,'; on or next to bad pixels',first,'; absent or untestable on other nights after asking every exposure (not in the first list):',len(res)); [print('    ',x) for x in res]

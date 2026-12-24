"""chip centres and pointing of the exposures from the text pages of the Legacy viewer (Data Lab's database was down). No pixels."""
import sys,json,re,requests; from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'python-astro-client/1.0'}; OBS=json.load(open('/home/user/tess-moving-objects/results/followup/peak3_final.json'))['observations']; N=[a+str(i) for a in 'NS' for i in range(1,32)]
def pg(a):
    e,c,l=a
    for _ in range(3):
        try:
            r=requests.get(f'https://www.legacysurvey.org/viewer/ccd/{l}/decam-{e}-{c}.xhtml',headers=H,timeout=40)
            t=re.sub(r'<[^>]*>|\s+|&nbsp;',' ',r.text); m=re.search(r'RA,Dec\s+([\d.]+),\s*([-+\d.]+)',t); b=re.search(r'boresight\s+([\d.]+),\s*([-+\d.]+)',t)
            return (e,c,float(m[1]),float(m[2]),float(b[1]),float(b[2])) if m and b else (e,c,None,r.status_code)
        except Exception as x: q=repr(x)
    return (e,c,None,q[:80])
if __name__=='__main__':
    J=[(1285454,c,'ls-dr11') for c in N]+[(o['expnum'],c,'ls-dr10') for o in OBS if o['expnum'] in (1003721,) for c in N]+[(o['expnum'],o['ccd'],'ls-dr10') for o in OBS if o['expnum'] not in (1285454,1003721)]
    with ThreadPoolExecutor(4) as x: R=list(x.map(pg,J))
    json.dump(R,open(sys.argv[1]+'/dat/ccds.json','w')); print(len(R),'bad',[r for r in R if r[2] is None])

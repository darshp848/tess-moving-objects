"""Which DR10 DECam CCDs hold parts of the regions of the listed DECam exposures. No pixels."""
import sys,re,requests,json; from orb import *; from fit2 import region; from concurrent.futures import ThreadPoolExecutor
X=np.load(D+f'out/{sys.argv[1]}.npz')['X']; J=[q for q in json.load(open(D+f'out/pred_{sys.argv[1]}.json')) if q['site']=='decam']; T=[]
for q in J:
    cv=np.array(q['cov']); w,v=np.linalg.eigh(cv); L=2.4477*w[1]**.5
    for f in np.linspace(-1,1,max(3,int(2*L/200)+1)): e,n=f*L*v[:,1]; T.append((q['image'],q['ra']+e/3600/np.cos(np.radians(q['dec'])),q['dec']+n/3600,round(float(f*L))))
def one(t):
    for k in range(4):
        try: s=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{t[1]:.5f}',dec=f'{t[2]:.5f}',layer='ls-dr10'),timeout=(10,90),headers={'User-Agent':'python-requests'}).text; return t,sorted(set(re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',s)))
        except requests.RequestException: pass
    return t,None
out={}
with ThreadPoolExecutor(3) as ex:
    for t,L in ex.map(one,T):
        if L is None: print('failed',t); continue
        me=[c for c,e in L if e==t[0]]; night=[(c,e) for c,e in L if e[:10]==t[0][:10]]; out.setdefault(t[0],[]).append((t[3],me)); out.setdefault('n'+t[0][:10],[]).extend(night)
for k,v in out.items(): print(k,v if k[0]=='c' else sorted(set(v)))
json.dump(out,open(D+'out/viewreg.json','w'))

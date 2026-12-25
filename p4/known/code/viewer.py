"""Proposal number of every image at the place of P4 on the P4 nights (Legacy Surveys viewer)."""
import json,re,os,requests,time
S=os.environ['S']; P=json.load(open(S+'/known/pos.json'))['A36']['positions']; out={}
for p in P:
    for lay in ('ls-dr10',):
        try: t=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=p['ra_deg'],dec=p['dec_deg'],layer=lay),headers={'User-Agent':'research-client'},timeout=60)
        except Exception as e: print(p['exp'],lay,repr(e)[:100]); continue
        x=re.sub(r'\s+',' ',re.sub(r'<[^>]*>',' ',t.text)); L=re.findall(r'(\w+) (\w+) (\d{5,8}) (\w+) , ([\d.]+) sec \(x,y ~ ([\d,]+)\) \(([^)]*?)\) \(observed (\S+) @ (\S+) = MJD ([\d.]+)\) \(proposal id ([^)]*)\)',x)
        d=[q for q in L if abs(float(q[9])-(__import__('ours').iso(p['utc_mid'])-2400000.5))<4]; out[f"{p['exp']} {lay}"]=d; print(p['exp'],lay,t.status_code,len(L),'near in time',[(q[0],q[1],q[2],q[3],q[4],q[7],q[8][:8],q[10],q[5]) for q in d],flush=True); time.sleep(1)
        if any(q[2]==str(p['exp']) for q in d): break
json.dump(out,open(S+'/known/work/viewer.json','w'))

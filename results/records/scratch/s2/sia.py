from orb import *; import requests,re,time; from concurrent.futures import ThreadPoolExecutor
lo,hi,st=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); x=np.load('j21_x.npy'); ds=np.arange(lo,hi,st); s=sky(x[None],[obs(J0-2400000.5+d,'geo') for d in ds],4.)[:,:,0]
def one(a):
    d,(ra,de)=a
    for k in range(5):
        try:
            t=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params=dict(POS=f'{ra:.5f},{de:.5f}',SIZE='0.8'),timeout=(15,100))
            if t.ok: break
        except requests.RequestException: pass
        time.sleep(3)
    else: return d,None
    F=re.findall(r'<FIELD[^>]*name="([^"]*)"',t.text); return d,[dict(zip(F,(v.replace('&amp;','&') for v in re.findall(r'<TD>(.*?)</TD>',q,re.S)))) for q in re.findall(r'<TR>(.*?)</TR>',t.text,re.S)]
out={}; first=True
with ThreadPoolExecutor(5) as ex:
    for d,R in ex.map(one,zip(ds,s)):
        if R is None: print(d,'failed',flush=True); continue
        if first and R: print(list(R[0].items())[:40]); first=False
        n=0
        for r in R:
            ref=(re.search(r'siaRef=([^&]*)',r.get('access_url','')) or [0,''])[1]; m=re.search(r'c4d_(\d{6})_(\d{6})',ref)
            try: mj=Time(r['date_obs'][:23]).mjd
            except Exception:
                if not m: continue
                a_,b_=m[1],m[2]; mj=Time(f'20{a_[:2]}-{a_[2:4]}-{a_[4:]} {b_[:2]}:{b_[2:4]}:{b_[4:]}').mjd
            dd=mj+2400000.5-J0
            if abs(dd-d)<=st/2+.01: out[ref]=dict(day=dd,mjd=mj,ref=ref,**{k:r.get(k) for k in ('obs_bandpass','exptime','proctype','prodtype','access_url','s_ra','s_dec','telescope','instrument_name','proposal_id')}); n+=1
        print(d,len(R),n,flush=True)
json.dump(sorted(out.values(),key=lambda r:r['day']),open(sys.argv[4],'w'))
for r in sorted(out.values(),key=lambda r:r['day']): print(round(r['day'],2),r['ref'][:60],r['obs_bandpass'],r['exptime'],r['proctype'],r['prodtype'])

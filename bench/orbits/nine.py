from bench_orb import *
G='/home/user/tess-moving-objects'
def get(b,o): return json.loads(subprocess.run(['git','-C',G,'show',f'origin/{b}:mpc/{o}.json'],capture_output=True,text=True).stdout)
B={'mpc-1':['A2','A13','A14'],'mpc-2':['A5','A11','A24'],'mpc-3':['A19','A27','A32']}; cs=[]
for b,L in B.items():
    for o in L:
        try: d=get(b,o)
        except Exception as e: print(o,'no file'); continue
        P=d['positions']; cs.append(dict(id=o,des=o,arc='x',orb=d['orbit'],verdict=d.get('verdict'),use=[dict(t=p['utc_mid'],ra=p['ra_deg'],de=p['dec_deg'],s=[p['rms_ra'],p['rms_dec']],stn=p['stn']) for p in P])); print(o,len(P),sorted({p['stn'] for p in P}),str(d.get('verdict'))[:80])
json.dump(cs,open('nine.json','w'))

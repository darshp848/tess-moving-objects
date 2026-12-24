"""Asks SkyBoT (sky) or JPL (far) again for the nights without an answer: retry.py OBJ sky|far"""
import json,subprocess,sys; from path import S
k,m=sys.argv[1:3]; b=[r for r in json.load(open(S+f'known/{m}_{k}.json')) if ('NO ANSWER' in str(r.get('skybot')) and '204' not in str(r['skybot'])) or 'Flag: -1' in str(r.get('skybot')) or 'no answer' in str(r.get('far'))+str(r.get('comet'))]
if m=='far':
    P={r['night']:r for r in json.load(open(S+f'known/sky_{k}.json'))}; b=[P[r['night']] for r in b]
print(len(b),'to ask'); 
if b: subprocess.run([sys.executable,'jpl.py' if m=='sky' else 'far.py',k,';'.join(f"{r['mjd']},{r['ra']},{r['dec']}" for r in b)]+(['sky'] if m=='sky' else []))

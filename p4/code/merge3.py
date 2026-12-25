import json,os
H=os.path.dirname(os.path.abspath(__file__))+'/../'; o=json.load(open(H+'first3.json'))
for f in ('sd1.json','sd2.json'):
    if os.path.exists(H+f): o.update(json.load(open(H+f)))
json.dump(o,open(H+'first3.json','w'),indent=1); print({k:(v.get('accepted'),v.get('passing'),v.get('error'),[ (s['sn'],s['width'],s['ratio'],s['mag'],s['dE'],s['dN'],s['ok']) for s in v.get('sources',[])]) for k,v in o.items() if k[0]=='s'})

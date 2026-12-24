import json,os; from orb import *; import dec
R=json.load(open(D+'out/cenF.json')); have=' '.join(os.listdir('/home/user/s1bright_data/ccd')); plan={}
for k,r in enumerate(R):
    O=[(c,e) for c,e in dec.exps(float(r['ra']),float(r['dec'])) if e[4:10]!=r['image'][4:10] and abs(int(e[8:10])-int(r['image'][8:10]))+abs(int(e[4:8])-int(r['image'][4:8]))>1]; nights=set(); n=0
    O.sort(key=lambda o:(o[0] not in have,o[0] not in plan))
    for c,e in O:
        if e[4:10] in nights: continue
        nights.add(e[4:10]); plan.setdefault(c,dict(e=e,p=[]))['p'].append(k); n+=1
        if n>=3: break
    print(r['image'],'other exposures',len(O),'chosen',n)
json.dump(plan,open(D+'out/g3plan.json','w')); print(len(plan),'chips, on disk',sum(c in have for c in plan))

import json,sys; from orb import *; import dlook
from g13s import snat
c=sys.argv[1]; q=json.load(open(D+'out/g3plan.json'))[c]; R=json.load(open(D+'out/cenF.json')); k=dlook.cat(c)
f=open(D+'out/g3.txt','a'); [f.write(json.dumps(dict(k=i,place=R[i]['image'],other=q['e'],sn=float(snat(k,float(R[i]['ra']),float(R[i]['dec']),1.)[0])))+'\n') for i in q['p']]

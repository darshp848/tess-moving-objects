#!/usr/bin/env python3
"""List of asteroid images for all codes: edge >= 60 px, rough place = JPL's place rounded to 0.0001 degree. usage: mklist.py WORKDIR"""
import json,glob,os,sys
W=sys.argv[1]; n=0
with open(W+'/list.csv.t','w') as f:
    f.write('id,image,ra,dec,band\n')
    for e in json.load(open(W+'/exp.json')):
        p=f"{W}/hz/{e['exp']}.json"
        if not os.path.exists(f"{W}/hz/{e['exp']}.ok"): continue
        for a in json.load(open(p))['got']:
            if 'fail' in a or a['edge']<60: continue
            f.write('%s_%s,%s-%s,%.4f,%.4f,%s\n'%(a['num'],a['exp'],a['exp'],a['ccd'],a['ra'],a['dec'],a['band'])); n+=1
os.replace(W+'/list.csv.t',W+'/list.csv'); print(n)

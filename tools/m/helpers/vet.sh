#!/bin/bash
# vet.sh sSSSS_C_D : all light checks of one finished field, and one picture sheet of the unmatched peaks
Y=/home/user/venv/bin/python; M=/home/user/tess-moving-objects/tools/m; cd /home/user/run-0af6b87
(nice timeout 55 $Y -W ignore $M/near.py $1 7.5 2>&1 | cut -c1-200 > /tmp/v1) & (nice timeout 58 $Y -W ignore /home/user/mlog/cross.py $1 7.5 2>&1 | cut -c1-420 | grep -v "known True" > /tmp/v2) & wait
nice timeout 55 $Y -W ignore $M/shortarc.py $1 7.0 2>&1 | grep -B1 -A1 moved > /tmp/v3
echo "== near"; cat /tmp/v1; echo "== crossing"; cat /tmp/v2; echo "== short arcs"; cat /tmp/v3; echo "== boxes"; (cd /home/user/tess-moving-objects; python3 tools/m/boxes.py $1 | cut -c1-420)
cd results/part-b; $Y - $1 <<'P'
import json, sys
from PIL import Image
n=sys.argv[1]; im=[]
for m,f in (('fast',n),('slow',n+'_slow')):
    r=json.load(open(f+'.json'))
    for d in ('fwd','rev'):
        i=0
        for h in r['peaks'][d]:
            if h['good'] and h['z']>=7.5:
                i+=1
                if not h.get('known'):
                    try: im.append(Image.open(f'{n}_{m}_{d}{i}.png').convert('RGB')); print(m,d,i,round(h['x'],1),round(h['y'],1),round(h['z'],1),'delta',round(h['delta'],1),'V',round(h['vet']['V'],1),'odd/even',round(h['vet']['odd'],1),round(h['vet']['even'],1),'seg',h['seg'])
                    except Exception as e: print('no picture',m,d,i,e)
if im:
    o=Image.new('RGB',(max(i.width for i in im),sum(i.height for i in im))); y=0
    for i in im[:5]: o.paste(i,(0,y)); y+=i.height
    o=o.crop((0,0,o.width,y)); o.save('/home/user/mlog/pics/now.png')
P

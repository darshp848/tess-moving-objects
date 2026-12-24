#!/bin/bash
# equeue.sh SECTOR CAM CCD TAG x y t vx vy : queue worker E's check of one track (own load, deleted afterwards)
x=${5%.*}; y=${6%.*}; f=/home/user/work/queue/s$1_$2_$3_$4.sh
python3 - "$@" > $f <<'P'
import sys,numpy as np
s,c,d,tag=sys.argv[1:5];x,y,t,vx,vy=map(float,sys.argv[5:10])
R=lambda a,b:(max(0,int((a-48)//128*128)),min(2048,int(-(-(b+48)//128)*128)))
r=R(y-abs(vy)*14-4,y+abs(vy)*14+4);k=R(x-abs(vx)*14,x+abs(vx)*14);D=f'/home/user/work/e_{s}_{c}_{d}'
print(f'''cd /home/user/work/etool; ../venv/bin/python -u load.py {s} {c} {d} {D} | tail -1; ../venv/bin/python ephem.py {D} | tail -1
echo "_{tag} {r[0]},{r[1]} {k[0]},{k[1]} {x} {y} {t} {vx} {vy}" | bash /home/user/work/e_run.sh {D} e_s{s}_{c}_{d}
rm -rf {D}''')
P
cat $f

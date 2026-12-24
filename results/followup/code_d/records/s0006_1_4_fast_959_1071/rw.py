import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d')
from decdiff import *
z=np.load('dec/diff.npz'); sn=z['sn']; w=WCS(sel(EXP[1][0],'ooi').header); s=sn[2225:2346,758:879]; print('masked share',(s==0).mean(),'max',s.max(),'at pred',sn[2285,819])
import requests
t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND="'DES=2022 RW100;'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'W84@399'",TLIST="'2458494.61595 2458495.61553'",QUANTITIES="'1,3,9,36'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'"),timeout=60).text; print(t.split('$$SOE')[1].split('$$EOE')[0] if '$$SOE' in t else t[-600:])
from collections import Counter
for sg in (1,-1):
    u=find(sn,np.where(sn!=0,sn,np.nan),w,30,sg,8); g=np.hypot((u['ra']-86.01413)*3527,(u['de']-11.65281)*3600)<90; print(sg,[(round(float(a)),round(float(b)),round(float(c),1)) for a,b,c in zip(((u['ra']-86.01413)*3527)[g],((u['de']-11.65281)*3600)[g],u['sn'][g])])

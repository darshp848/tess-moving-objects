from e7 import *
h,S=pickle.load(open(W+'run/ck46/orbit.pkl','rb')); C=f.Cloud(S,8000,-60,60,h=2.); mj=C.T0-2400000.5
import requests
for d in (-32,-16,0,16,32):
    j=mj+d+2400000.5; t=requests.get(known.HZ,params=dict(format='text',COMMAND="'2021 CK46;'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'I41@399'",START_TIME=f"'JD{j}'",STOP_TIME=f"'JD{j+.01}'",STEP_SIZE="'1d'",QUANTITIES="'1,9,36'",CSV_FORMAT="'YES'",ANG_FORMAT="'DEG'"),timeout=60).text
    v=[x.strip() for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]; E,N=f.offsets(C.at(mj+d,'ztf'),float(v[3]),float(v[4])); k=np.hypot(E,N); print(d,v[3:9],'nearest cloud orbit',k.min().round(1),'arcsec; cloud middle off',np.median(E).round(1),np.median(N).round(1))

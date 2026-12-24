"""TESS position relative to the Sun (ICRF, au) from Horizons, hourly. usage: ephem.py DIR"""
import sys,json,requests,numpy as np
D=sys.argv[1]; T=[b['t'] for b in json.load(open(D+'/bins.json'))['bins']]
r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',timeout=60,params={'format':'json','COMMAND':"'-95'",'OBJ_DATA':'NO','MAKE_EPHEM':'YES','EPHEM_TYPE':'VECTORS','CENTER':"'500@10'",'REF_PLANE':'FRAME','OUT_UNITS':'AU-D','VEC_TABLE':'1','CSV_FORMAT':'YES','START_TIME':f"'JD {min(T)+2457000-.1:.4f}'",'STOP_TIME':f"'JD {max(T)+2457000+.1:.4f}'",'STEP_SIZE':'1h'}).json()['result']
x=[l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
a=np.array([[float(q[0])-2457000]+[float(v) for v in q[2:5]] for q in x]); np.savetxt(D+'/tess.txt',a,fmt='%.10f'); print(len(a),a[0])

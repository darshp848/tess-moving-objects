from vet import *
import requests
def gettrack(sec,id):
 path=Path(f'known/{id}.json')
 if path.exists():return json.loads(path.read_text())
 start,end=('2019-11-27','2019-12-25') if sec==19 else ('2020-03-19','2020-04-16')
 cmd=id if id.isdigit() else 'DES='+id
 p=dict(format='json',COMMAND="'"+cmd+";'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'500@-95'",START_TIME="'"+start+"'",STOP_TIME="'"+end+"'",STEP_SIZE="'2h'",QUANTITIES="'1,9'",CSV_FORMAT='YES',ANG_FORMAT='DEG',CAL_FORMAT='JD',EXTRA_PREC='YES')
 res=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=p,timeout=35)
 text=res.json()['result'];assert '$$SOE' in text,text[:250]
 lines=text.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
 A=[[float(l.split(',')[k]) for k in (0,3,4)] for l in lines]
 out=dict(url=res.url,ephemeris=A)
 path.write_text(json.dumps(out))
 return out
for sec,id in [(23,'136472'),(23,'2007 FO51'),(19,'54598')]:
 a=np.array(gettrack(sec,id)['ephemeris'])
 for suf in ['', '_h']:
  if not Path(f's{sec}{suf}/frames.json').exists():continue
  dest,t,w,q=setup(str(sec)+suf)
  xy=w.all_world2pix(CubicSpline(a[:,0]-2457000+69/86400,a[:,1:])(t),0)
  print(sec,id,suf,metrics(q,xy))
  np.save(dest/(id+'.npy'),xy)

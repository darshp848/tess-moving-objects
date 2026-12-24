import sys,pickle,numpy as np,requests,io,csv,json,time; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
from scipy.interpolate import CubicSpline
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; which=sys.argv[1]; W=float(sys.argv[2])
h,P=pickle.load(open(S+which+'.pkl','rb')); T0=2457000+P['t0']
def q(s):
    e=''
    for i in range(12):
        try:
            r=requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),timeout=(10,100))
            if r.status_code==200: return list(csv.DictReader(io.StringIO(r.text)))
            e=str(r.status_code)+r.text[-300:].replace('\n',' ')
            if r.status_code==400: break
        except requests.RequestException as x: e=type(x).__name__
        time.sleep(8+4*i)
    return e
p=dict(format='text',COMMAND="'-139479'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'500@0'",START_TIME=f"'JD{T0-W-2}'",STOP_TIME=f"'JD{T0+W+2}'",STEP_SIZE="'6h'",VEC_TABLE="'1'",CSV_FORMAT="'YES'",REF_PLANE="'FRAME'",OUT_UNITS="'AU-D'")
rows=[l.split(',') for l in known.get(known.HZ,p).text.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; A=np.array([[float(c[0])]+[float(v) for v in c[2:5]] for c in rows]); G=CubicSpline(A[:,0],A[:,1:])
O=orbit.Orbits(P['bary'],P['jd'],T0-W-4,T0+W+4)
# on-board time: OBMT rev = 6 h; J2015.0 + (rev - 1717.6256)/1461 yr
jd2n=lambda jd:(1717.6256+(jd-2457023.5+.5)/365.25*1461)*21600/204.8e-6
n2jd=lambda n:2457023+(n*204.8e-6/21600-1717.6256)/1461*365.25
tot=0; hits=[]; fail=[]
for d in np.arange(np.floor(T0-W),T0+W,1.):
    ts=np.linspace(d,d+1,5); c=[known.unit2sky(O.seen(t,G(t))[0]) for t in ts]; ra=np.array([x[0] for x in c]); de=np.array([x[1] for x in c]); m=30/3600; cs=np.cos(np.radians(de.mean()))
    a,b=int(jd2n(d))<<17,int(jd2n(d+1))<<17
    r=q(f"select transit_id,g_mag,g_class,virtual_object_flag,ra_low_precision as ra,dec_low_precision as de from gaiadr4.onboard_detection_af_xp where ra_low_precision between {ra.min()-m/cs:.5f} and {ra.max()+m/cs:.5f} and dec_low_precision between {de.min()-m:.5f} and {de.max()+m:.5f} and transit_id between {a} and {b}")
    if isinstance(r,str): fail.append((round(d-T0,1),r[:200])); print('fail',fail[-1],flush=True); 
    else:
        tot+=len(r)
        for x in r:
            t=n2jd((int(x['transit_id'])>>17)&(2**42-1)); ra_,de_=known.unit2sky(O.seen(t,G(t))[0]); s=np.hypot((ra_-float(x['ra']))*cs,de_-float(x['de'])).min()*3600
            hits.append((round(float(s),1),round(t-T0,3),x['g_mag'],x['g_class'],x['virtual_object_flag'],round(float(x['ra']),5),round(float(x['de']),5)))
        print(round(d-T0,1),len(r),min([z[0] for z in hits[-len(r):]]) if r else None,flush=True)
    if len(fail)>=4 and not tot: print('service unusable'); break
hits.sort(); json.dump(hits,open(S+which+'_gaia.json','w')); print('rows',tot,'failed days',len(fail)); [print(z) for z in hits[:20]]

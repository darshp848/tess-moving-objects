"""The same orbit program on a known object of similar distance: public W84 positions from the MPC, against JPL's elements at the same epoch."""
import requests; import orb,sys; from m5 import *
for d in sys.argv[1:]:
    r=requests.get('https://data.minorplanetcenter.net/api/get-obs',json={'desigs':[d],'output_format':['OBS80']},timeout=60,headers={'User-Agent':'python-requests'}).json(); T=[]
    if 'OBS80' not in str(r)[:200]: print(str(r)[:300]); sys.exit()
    for l in str((r[0] if isinstance(r,list) else r)['OBS80']).split('\n'):
        if l[77:80]!='W84': continue
        y,mo,da=l[15:32].split(); t=Time(f'{y}-{mo}-01').mjd+float(da)-1; h,m,s_=l[32:44].split(); a,b,c=l[44:56].split(); T.append((t,15*(float(h)+float(m)/60+float(s_)/3600),(-1 if '-' in a else 1)*(abs(float(a))+float(b)/60+float(c)/3600)))
    print(d,len(T),[round(q[0]) for q in T[::max(1,len(T)//8)]],flush=True)
    if len(T)<8 or len(sys.argv)>2: continue
    st=max(1,len(T)//14); T=T[::st]; M=[dict(mjd_mid=o[0],ra=o[1],dec=o[2],e_ra=.07,e_dec=.07) for o in T]
    u=f.get('https://ssd.jpl.nasa.gov/api/horizons.api',dict(format='text',COMMAND=f"'{d};'" if d.isdigit() else f"'DES={d};'",EPHEM_TYPE='VECTORS',CENTER="'500@0'",TLIST=f"'{O.T0}'",TLIST_TYPE='JD',OUT_UNITS='AU-D',REF_PLANE='FRAME',CSV_FORMAT='YES',OBJ_DATA='NO',VEC_TABLE='2')).text; v=np.array([float(z) for z in u[u.index('$$SOE')+5:u.index('$$EOE')].strip().split(',')[2:8]])
    s=v*(1+np.array([1e-3,-1e-3,1e-3,2e-3,-2e-3,1e-3])); x,C,q,c2=orb.go(M,s); a,b,e=O.el(x),O.el(v),O.elerr(x,C,60); print('start 0.1 to 0.2 percent off; n',len(M),'chi2 %.1f rms %.3f'%(c2,np.sqrt(np.mean((q*.07)**2)))); [print(k,'ours %.5f JPL %.5f ours error %.5f'%(a[k],b[k],e[k])) for k in('a','e','i','q','node','r')]

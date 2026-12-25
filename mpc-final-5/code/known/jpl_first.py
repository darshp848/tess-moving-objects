"""JPL, all classes, where the two-pass question is not answered. Step 1: sb_ident first pass only (JPL's quick places), all asteroids and comets whose place within its stated error touches the box.
Step 2: JPL Horizons (full computation) for every body whose quick place is within LIM arcmin, and for every body of our own computation within 15 arcmin.
jpl_first.py POS.json ALL.json OUT.json [index...]   One request at a time to each of two services."""
import sys,json,time,re,requests,numpy as np,core,ours
A=json.load(open(sys.argv[1]))['A36']['positions']; ALL=json.load(open(sys.argv[2]))['dates']; OUT=sys.argv[3]; IDX=[int(x) for x in sys.argv[4:]] or range(len(A)); UA={'User-Agent':'research-client'}; LIM=20
try: res=json.load(open(OUT))
except Exception: res={}
def sx(ra,de):
    t=round(ra/15*3600,2); a=round(abs(de)*3600,1); return '%02d-%02d-%05.2f'%(t//3600,t%3600//60,t%60),('M' if de<0 else '')+'%02d-%02d-%04.1f'%(a//3600,a%3600//60,a%60)
ang=lambda s,f:f*(-1 if s.strip()[0]=='-' else 1)*sum(abs(float(x))/60**i for i,x in enumerate(re.split(r"[:' \"]+",s.strip().strip('"'))[:3]))
def get(u,p,tmo=280):
    for k in range(4):
        try:
            r=requests.get(u,params=p,headers=UA,timeout=tmo)
            if r.status_code==200: return r
            print('http',r.status_code,flush=True)
        except Exception as e: print(type(e).__name__,flush=True)
        time.sleep(8*(k+1))
def first(u,s,ra,de,hw,**x):
    a,d=sx(ra,de); r=get('https://ssd-api.jpl.nasa.gov/sb_ident.api',{'mpc-code':s,'obs-time':u[:19].replace('T','_'),'mag-required':'false','two-pass':'false','fov-ra-center':a,'fov-dec-center':d,'fov-ra-hwidth':hw,'fov-dec-hwidth':hw,**x})
    if r is None: return None
    j=r.json(); F=j['fields_first']; i=[F.index(next(f for f in F if f.startswith(w))) for w in ('Object name','Astrometric RA','Astrometric Dec','Est. error RA','Est. error Dec')]; D=j.get('data_first_pass',[])
    return [(q[i[0]],float(np.linalg.norm(core.unit(ang(q[i[1]],15),ang(q[i[2]],1))-core.unit(ra,de))*core.AS),q[i[3]],q[i[4]]) for q in D]
def hz(name,utc,stn):
    m=re.match(r'\s*\(?(\d+)\)?(\s|$)(?!\w\w?\d*\s*$)',name) if not re.match(r'\s*\d{4} [A-Z]{2}',name) else None; m2=re.search(r'(\d{4} [A-Z]{2}\d*)',name)
    c=(m[1]+';') if m else ('DES='+(m2[1] if m2 else name.strip())+';')
    r=get('https://ssd.jpl.nasa.gov/api/horizons.api',{'format':'text','COMMAND':f"'{c}'",'OBJ_DATA':'NO','MAKE_EPHEM':'YES','EPHEM_TYPE':'OBSERVER','CENTER':f"'{stn}@399'",'TLIST':f"'{ours.iso(utc):.6f}'",'QUANTITIES':"'1,3,9'",'ANG_FORMAT':'DEG','CSV_FORMAT':'YES'},60)
    z=re.search(r'\$\$SOE\n(.*?)\n\$\$EOE',r.text,re.S) if r else None
    if not z: return None
    q=[x.strip() for x in z[1].split(',')]; return [float(x) for x in q[3:7]]+[q[8] if len(q)>8 else None]
for n in IDX:
    p=A[n]; d=p['utc_mid']; u,s,ra,de=d,p['stn'],p['ra_deg'],p['dec_deg']; R=res.setdefault(d,{}); t=time.time()
    if not R.get('first'):
        L=first(u,s,ra,de,.055)
        if L is not None:
            L.sort(key=lambda q:q[1]); R['first']=dict(returned=len(L),within_lim=[q for q in L if q[1]<LIM*60],nearest=L[:3])
        json.dump(res,open(OUT,'w'),indent=1)
    names={q[0].strip():'jpl first pass' for q in (R.get('first') or {}).get('within_lim',[])}; key=lambda x:(re.search(r'\d{4} [A-Z]{2}\d*',x) or [x])[0]; have={key(x) for x in names}
    for q in ALL['A36 '+d]['nearest']+ALL['A36 '+d]['within_3arcmin']:
        if key(q['name']) not in have: names[q['name']]='own computation'; have.add(key(q['name']))
    H=R.setdefault('horizons',{})
    for x,src in names.items():
        if H.get(x): continue
        v=hz(x,u,s); H[x]=None if v is None else dict(sep=round(float(np.linalg.norm(core.unit(v[0],v[1])-core.unit(ra,de))*core.AS),1),motion=[round(v[2],2),round(v[3],2)],mag=v[4],source=src); json.dump(res,open(OUT,'w'),indent=1); time.sleep(.3)
    G=sorted([(v['sep'],k,v['motion'],v['mag']) for k,v in H.items() if v])[:3]; print(d,round(time.time()-t),'s first',(R.get('first') or {}).get('returned'),'near',len((R.get('first') or {}).get('within_lim',[])),'horizons',len(H),'no place',[k for k,v in H.items() if v is None],G,flush=True)

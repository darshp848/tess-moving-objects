"""Known asteroids on the same exposures against JPL Horizons (W84, middle of the exposure). ast.py find | meas"""
import sys,time,requests; from m24 import *; from run import L
H0={'User-Agent':'python-astro-client/1.0'}
def ident(ra,dec,jd,hw,vm):
    hm=lambda v:f'{int(v):02d}-{int(v%1*60):02d}-{(v*60%1)*60:05.2f}'
    q={'mpc-code':'W84','obs-time':Time(jd,format='jd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':hm(ra/15),'fov-dec-center':('M' if dec<0 else '')+hm(abs(dec)),'fov-ra-hwidth':f'{hw/np.cos(np.radians(dec)):.4f}','fov-dec-hwidth':f'{hw:.4f}','two-pass':'true','suppress-first-pass':'true','req-elem':'false','vmag-lim':str(vm)}
    for k in range(3):
        try: r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=q,timeout=170,headers=H0); j=r.json(); return j
        except Exception as e: print('retry',repr(e)[:80]); time.sleep(10)
def hz(n,mjd,q='1,3,9,36'):
    p=dict(format='json',OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",CSV_FORMAT="'YES'",COMMAND=f"'{n}'",EPHEM_TYPE="'OBSERVER'",CENTER="'W84@399'",QUANTITIES=f"'{q}'",TLIST=f"'{mjd+2400000.5:.9f}'",ANG_FORMAT="'DEG'",EXTRA_PREC="'YES'")
    for k in range(4):
        try: s=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=p,timeout=60,headers=H0).json()['result']; return s.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')
        except Exception as e: time.sleep(5*(k+1))
if __name__=='__main__':
    SEL=sys.argv[1].split(','); done=json.load(open(W+'ast.json')) if os.path.exists(W+'ast.json') else {}
    for t in SEL:
        o=L[t]; h=fits.getheader(f.D+o['id']+'_image.fits'); R=dict(exptime=h['EXPTIME']); m=Time(h['DATE-OBS'],scale='utc').mjd+h['EXPTIME']/2/86400; j=ident(o['ra'],o['dec'],m+2400000.5,1.0,21.0); rows=j.get('data_second_pass') or j.get('data_first_pass') or []; fl=j.get('fields_second') or j.get('fields_first'); print(t,o['filt'],'exp',R['exptime'],'bodies',len(rows),fl,flush=True); c=[]
        for r in rows:
            import re; nm=r[0]; mm=re.match(r'\s*(\d+)\s',nm); c.append((nm.strip(),(mm.group(1)+';') if mm else ('DES='+re.search(r'\((.*?)\)',nm).group(1)+';') if '(' in nm else nm.strip(),r))
        c=[q for q in c if q[1][0].isdigit()]; n=0
        def sp(q):
            try: return -np.hypot(float(q[2][-2]),float(q[2][-1]))
            except: return 0
        c.sort(key=sp)
        for nm,des,r in c[:14]:
            if n>=3: break
            v=hz(des,m)
            if not v: print('  no ephemeris',nm); continue
            ra,de=float(v[3]),float(v[4]); vra,vde=float(v[5]),float(v[6]); s3=v[-3:-1]
            x=[e for e in f.list_exposures(ra,de) if e['name']==t]
            if not x: continue
            x=x[0]
            if not(20<x['x']<2026 and 20<x['y']<4074): continue
            try: f.ccd(x['lay'],x['id'])
            except Exception as e: print('  fetch',repr(e)[:80]); continue
            F=Frame(x['id']); P=build(F)[0]; G=stars(F,P,gaia(ra,de,F.mid)); cd=np.cos(np.radians(de)); X,Y=map(float,F.w.all_world2pix(ra,de,0)); T=tie(G,X,Y); X,Y=map(float,F.w.all_world2pix(ra-T['E']/3600/cd,de-T['N']/3600,0)); q=pfit(F,P,X,Y,lim=4)
            if q is None: print('  no fit',nm); continue
            T=tie(G,q[0],q[1]); a,d=sky(F,T,q[0],q[1]); dE,dN=(a-ra)*cd*3600,(d-de)*3600; sp_=np.hypot(vra,vde); al=(dE*vra+dN*vde)/sp_; ac=(dE*vde-dN*vra)/sp_; ce,cn=xy2en(F,q[4],q[5]); er=float(np.hypot(max(ce,cn),np.hypot(max(T['tie']),.02))); bad=int(F.bad[int(q[1])-3:int(q[1])+4,int(q[0])-3:int(q[0])+4].sum())
            z=dict(image=t,name=nm,des=des,ccd=x['id'],ra=a,dec=d,jpl=[ra,de],dE=dE,dN=dN,speed_as_h=sp_,along=al,across=ac,dt_s=al/sp_*3600,dt_limit_3sig_s=3*er/sp_*3600,err=er,sn=q[2]/q[3],chi2=q[6],n_gaia=T['n'],flag=bad,jpl_3sig=s3,trail_as=sp_*F.exp/3600); done.setdefault(t,[]).append(z); n+=1
            print('  %-28s %s dE %+.3f dN %+.3f | %.1f"/h along %+.3f across %+.3f = %+.1f s; would show %.0f s; err %.3f S/N %.0f chi2 %.1f n %d flag %d jpl3s %s trail %.2f'%(nm,x['id'],dE,dN,sp_,al,ac,z['dt_s'],z['dt_limit_3sig_s'],er,z['sn'],q[6],T['n'],bad,s3,z['trail_as']),flush=True); json.dump(done,open(W+'ast.json','w'),indent=1,default=float)

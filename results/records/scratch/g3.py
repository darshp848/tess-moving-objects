import sys,pickle,re,json,time,numpy as np
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; sys.path[:0]=['/home/user/tess-moving-objects']; sys.path.append(S+'dfn')
from search import orbit,known
from scipy.interpolate import CubicSpline
import pyarrow.parquet as pq, datafusion as dfn
from datafusion.object_store import Http
W=75.; HOST='cdn.gea.esac.esa.int'; ROOT=f'https://{HOST}/Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/'
n2jd=lambda ns:2457023+(ns/21600e9-1717.6256)/1461*365.25; jd2n=lambda jd:(1717.6256+(jd-2457023)/365.25*1461)*21600e9
t=pq.read_table(S+'gaiadl/sl.parquet',columns=['obmt_time','ra_fov1','dec_fov1','ra_fov2','dec_fov2']); ob=t['obmt_time'].to_numpy(); fov=[(t[f'ra_fov{k}'].to_numpy().astype(float),t[f'dec_fov{k}'].to_numpy().astype(float)) for k in (1,2)]; jd=n2jd(ob); print('scan law',n2jd(ob[0]),n2jd(ob[-1]),len(ob))
files=[(int(m[1]),l.split('\t')[0][2:]) for l in open(S+'gaiadl/sizes.txt') if (m:=re.search(r'rev(\d+)-(\d+)_',l))]; st=np.array(sorted({a for a,_ in files}))
for w in sys.argv[1:]:
    h,P=pickle.load(open(S+w+'.pkl','rb')); T0=2457000+P['t0']
    p=dict(format='text',COMMAND="'-139479'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'500@0'",START_TIME=f"'JD{T0-W-2}'",STOP_TIME=f"'JD{T0+W+2}'",STEP_SIZE="'6h'",VEC_TABLE="'1'",CSV_FORMAT="'YES'",REF_PLANE="'FRAME'",OUT_UNITS="'AU-D'")
    A=np.array([[float(c[0])]+[float(v) for v in c[2:5]] for c in (l.split(',') for l in known.get(known.HZ,p).text.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'))]); G=CubicSpline(A[:,0],A[:,1:]); O=orbit.Orbits(P['bary'],P['jd'],T0-W-4,T0+W+4)
    m=np.where(abs(jd-T0)<W)[0]; tt=np.arange(T0-W-1,T0+W+1.1,.5); U=np.array([(lambda u:u/np.linalg.norm(u))(O.seen(a,G(a))[0].mean(1)) for a in tt]); c=CubicSpline(tt,U)(jd[m]); c/=np.linalg.norm(c,axis=1)[:,None]; win=[]
    for k,(a,d) in enumerate(fov):
        s=np.rad2deg(np.arccos(np.clip((known.sky2unit(a[m],d[m]).T*c).sum(1),-1,1))); i=np.where(s<.75)[0]
        for g in np.split(i,np.where(np.diff(i)>30)[0]+1):
            if len(g): win.append((ob[m[g[0]]],ob[m[g[-1]]],k+1,s[g].min()))
    print(w,'field crossings within 0.75 deg:',len(win),[(round(n2jd(a)-T0,2),f,round(q,2)) for a,b,f,q in win],flush=True); hits=[]; tot=0
    for a,b,f,q0 in win:
        a-=15e9; b+=15e9; day=st[np.searchsorted(st,a//21600e9,side='right')-1]; n=0
        for att in range(4):
            try:
                T=[]; ctx=dfn.SessionContext(); ctx.register_object_store('https://',Http('https://'+HOST),HOST)
                for r,pn in files:
                    if r!=day: continue
                    ctx.register_parquet('t',ROOT+pn); T+=ctx.sql(f'select transit_id,ra_low_precision,dec_low_precision,g_mag,virtual_object_flag from t where transit_id between {int(a//204800)<<17} and {int(b//204800)<<17}').collect(); ctx.deregister_table('t')
                break
            except Exception as e: err=str(e)[:160]; time.sleep(3)
        else: print('failed',err); continue
        if not T: print('  no rows',round(n2jd(a)-T0,2)); continue
        g=lambda k:np.concatenate([x.column(k).to_numpy(zero_copy_only=False) for x in T]); tid,ra,de,mag,vf=[g(k) for k in range(5)]; tj=n2jd((tid>>17).astype(float)*204800)
        jm=n2jd((a+b)/2); u=O.seen(jm,G(jm))[0]; r_,d_=known.unit2sky(u); cs=np.cos(np.radians(d_.mean())); near=np.where((abs(ra-r_.mean())*cs<.05)&(abs(de-d_.mean())<.05))[0]; tot+=len(near); best=[]
        for i in near:
            rr,dd=known.unit2sky(O.seen(tj[i],G(tj[i]))[0]); s=np.hypot((rr-ra[i])*cs,dd-de[i]).min()*3600
            if s<60: best.append((round(float(s),1),round(float(tj[i]-T0),3),round(21-mag[i]/64,2),int(vf[i]),round(float(ra[i]),5),round(float(de[i]),5)))
        best.sort(); print('  day %.2f fov %d rows %d, within 3 arcmin box %d, within 60 arcsec %d, nearest'%(n2jd(a)-T0,f,len(tid),len(near),len(best)),best[:3],'spread',round(float(np.hypot((r_-np.median(r_))*cs,d_-np.median(d_)).max()*3600),1),flush=True)

import sys,glob,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); from meas import *
T=[('j15z','c4d_150110_072643',115.040008,4.904465,57032.310602),('m15v','c4d_150308_032751',113.977311,5.203092,57089.145208),('m15v','c4d_150308_033050',113.977311,5.203092,57089.145208),
   ('n17r','c4d_171113_055716',120.456674,3.416761,58070.248366),('n17r','c4d_171113_060105',120.456568,3.416795,58070.251476),('o17g','c4d_181017_073736',121.900961,3.108127,58408.318943),('o17z','c4d_181017_084624',121.901188,3.107640,58408.366497),
   ('n03z','c4d_181103_073354',121.943879,2.961017,58425.316036),('n04r','c4d_181104_061929',121.942611,2.953661,58426.263945),('j27i','c4d_190127_042247',120.666874,2.812684,58510.18319),('j28i','c4d_190128_050202',120.644677,2.817535,58511.21041),
   ('j24z','c4d_240130_024411',127.861274,0.176457,60339.115278),('j24z','c4d_240130_024615',127.861274,0.176457,60339.115278)]
out={}
for tag,c4d,ra,de,mw in T:
    fn=[f for f in glob.glob(D+tag+'__*.pkl') if c4d in pickle.load(open(f,'rb'))['c4d']][0]; d=load(fn); sn,f,s,(x,y),im,bad,fw,F=snr(d,ra,de); p=gfit(im,x,y,fw); r2,d2=[float(v) for v in d['w'].all_pix2world(p[1]+d['x0'],p[2]+d['y0'],0)]
    h=d['h']; mj=h.get('MJD-OBS') or d['h0'].get('MJD-OBS'); ex=h.get('EXPTIME') or d['h0'].get('EXPTIME'); mid=float(mj)+float(ex)/2/86400
    print(f'{c4d} DATE-OBS {h.get("DATE-OBS") or d["h0"].get("DATE-OBS")} MJD-OBS {float(mj):.6f} exp {ex}: middle {mid:.6f}; worker used {mw:.6f} (difference {(mw-mid)*86400:+.0f} s); my place {r2:.6f} {d2:.6f}, S/N {sn:.1f}')
    out.setdefault(mw,[]).append((mid,r2,d2,sn))
with open('/home/user/data/fu/review_s7/mypos.txt','w') as f, open('/home/user/data/fu/review_s7/mytimes.txt','w') as g:
    for mw,v in out.items():
        v=np.array(v); w=v[:,3]**2; m=(v[:,:3]*w[:,None]).sum(0)/w.sum(); f.write(f'{mw:.6f} {m[1]:.7f} {m[2]:.7f} {m[0]:.6f}\n')

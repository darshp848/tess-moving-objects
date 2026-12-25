"""JPL two-pass question for all asteroids in a box of 3.3 arcmin half width, cut in parts so that it is answered. jpl_split.py POS OUT INDEX...  Parts: numbered and unnumbered, or by class. Control in each part: the box is also put on a listed body of our own computation."""
import sys,json,time,requests
src=open(sys.path[0]+'/jpl_ctl.py').read(); P0=sys.argv[1]; OUT=sys.argv[2]; ID=list(map(int,sys.argv[4:])); sys.argv=['x',P0,sys.argv[3],OUT]
exec(open(sys.path[0]+'/jpl_first.py').read().split('\nfor n in IDX:')[0]); exec(src[src.index('def two('):src.index('\nfor p in A:')]); r_={}
for n in ID:
    p=A[n]; d=p['utc_mid']; r_[d]={}
    for nm,x in (('numbered',{'sb-kind':'a','sb-ns':'n'}),('unnumbered',{'sb-kind':'a','sb-ns':'u'})):
        t=time.time(); r_[d][nm]=two(d,p['stn'],p['ra_deg'],p['dec_deg'],.055,**x); json.dump(r_,open(OUT,'w'),indent=1); print(d,nm,round(time.time()-t),r_[d][nm],flush=True)

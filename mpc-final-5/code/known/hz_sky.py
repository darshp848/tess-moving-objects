"""JPL Horizons places of every body that SkyBoT lists within 15 arcmin, on the nights where JPL's own search for all asteroids gives no answer. hz_sky.py POS SKY.json OUT INDEX..."""
import sys,json,re
src=open(sys.path[0]+'/jpl_first.py').read(); a=sys.argv[1:]; sys.argv=['x',a[0],a[3],a[2]]; exec(src.split('\nfor n in IDX:')[0]); SK=json.load(open(a[1]))['nights']; out={}
for n in map(int,a[4:]):
    p=A[n]; d=p['utc_mid']; o=out[d]=[]
    for q in SK['A36 '+d]['skybot']['objects']:
        num,nm=q['name'].split(' ',1); v=hz(num if num!='-' else nm,d,p['stn'])
        o.append(dict(name=q['name'],skybot=q['sep'],horizons=None if v is None else round(float(np.linalg.norm(core.unit(v[0],v[1])-core.unit(p['ra_deg'],p['dec_deg']))*core.AS),1),motion=v and v[2:4]))
    print(d,len(o),o,flush=True); json.dump(out,open(a[2],'w'),indent=1)

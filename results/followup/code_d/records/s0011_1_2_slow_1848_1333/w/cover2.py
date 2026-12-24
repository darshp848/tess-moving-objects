"""Share of the allowed orbits on a CCD for every DECam exposure that SSOIS names, from the field centre and the CCD layout (good to about 10 px)."""
from getccd import *
O_=[o for o in json.load(open(D+'ssois2.json')) if 'DECam' in o['tel'] and abs(o['day'])<float(sys.argv[1])]; LY=json.load(open(D+'layout.json')); h_,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,2000,-2500,2790,h=8.); m0=C.T0-2400000.5; CF=D+'centres.json'; CC=json.load(open(CF)) if os.path.exists(CF) else {}
def one(o):
    if o['im'] in CC: return
    for v in ('v1','ls11','vx','a1','ls9'):
        try: q=cut(f"{o['im']}_ooi_{o['filt'][0] if o['filt'][:2]!='VR' else 'VR'}_{v}",30,229.,-40.9,.004,2)[0].header; CC[o['im']]=[q['CRVAL1'],q['CRVAL2'],q['MJD-OBS'],q['EXPTIME'],q.get('MAGZERO'),q.get('FWHM'),v,q.get('NAXIS2')]; return
        except Exception as e: err=str(e)[:80]
    print('no answer',o['im'],o['filt'],err)
with ThreadPoolExecutor(4) as p: list(p.map(one,O_))
json.dump(CC,open(CF,'w'))
for o in O_:
    if o['im'] not in CC: continue
    a0,b0,mj,ex,zp,fw,v,_=CC[o['im']]; a,b=known.unit2sky(C.at(mj+ex/2/86400,'decam')); cb=np.cos(np.radians(b0)); x,y=((a-a0+180)%360-180)*cb,b-b0; s=np.zeros(len(a),bool)
    for k,(u,w) in LY.items(): s|=(abs(x-u)<.2626*2030/3600)&(abs(y-w)<.2626*1010/3600) if True else 0
    o['share']=float(s.mean()); print(o['im'],o['filt'],round(o['day'],2),'exp',ex,'zp',zp,'fwhm',fw,v,'share',round(o['share'],3),flush=True)
json.dump(O_,open(D+'cover2.json','w'))

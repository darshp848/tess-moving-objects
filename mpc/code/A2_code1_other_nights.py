"""other nights: highest forced S/N within 1 arcsec of the place, and the 5-sigma limit against PS1 magnitudes"""
import sys; sys.path.insert(0,'/tmp/w/A2_c1/code')
import json,A2_code1 as C,numpy as np,os
MAG=dict(g=22.9,r=21.9,i=21.5,z=21.2)   # A2, SDSS 2009 (own values are compared below)
R=json.load(open('/tmp/w/A2_c1/oth2.in')); part,n=int(sys.argv[1]),int(sys.argv[2]); O=[]
for q in R[part::n]:
    try:
        im=C.load_decam_viewer(q['key'],mask=False); C.prepare(im,q['cat'],q['ra'],q['dec']); im['HF']=HF=int(round(2.4*im['fwhm_fit'])); x,y=C.unsky(im,q['ra'],q['dec']); B,sf,nb,md=C.noise(im,x,y,n=250); s=C.search(im,im['P'],x,y,HF,1/im['scale']); r=C.fit(im,im['P'],x,y,HF,free=False); f=C.fit(im,im['P'],s[1],s[2],HF,maxshift=1.5/im['scale']); zp=C.zeropoint(im,q['cat'])
        H=int(6/im['scale']); st=C.stamp(im,x,y,H); np.save(f"/tmp/w/A2_c1/s/oth_{q['key']}_{q['tag']}.npy",st[0]/np.median(st[2]))
        dist=np.hypot(f['x']-x,f['y']-y)*im['scale'] if f else None
        im['mid'].precision=0
        o=dict(q,date=im['mid'].isot,band=im['band'],sn_max_1as=s[0]/sf,sn_at_place=r['f']/sf,fit_sn=f['f']/sf if f else None,fit_dist=dist,lim5=zp[0]-2.5*np.log10(5*sf) if zp else None,fwhm=im['fwhm_fit']*im['scale'],n_gaia=im['n_gaia'])
        o['expected_sn']=5*10**(.4*(o['lim5']-MAG[im['band']])) if zp else None
    except Exception as e: o=dict(q,error=repr(e)[:200])
    O.append(o); print({k:(round(v,2) if isinstance(v,float) else v) for k,v in o.items()},flush=True); json.dump(O,open(f'/tmp/w/A2_c1/oth2.out{part}','w'),default=float)

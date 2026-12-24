"""Code 2 minus code 1, per image, east and north (arcsec)."""
from orbit import *
A=json.load(open(W+'code1_locked.json')); B=json.load(open('/home/user/tess-moving-objects/mpc/code2/A24.json')); b={x['image']:x for x in B['positions']}; print('code 1 locked',A['written_utc'],'code 2 written',B['written_utc']); D={}
for o in A['positions']+[dict(x,rms=None) for x in A['failed'] if x['ra']]:
    x=b.get(o['image'])
    if not x: print(o['image'],'not in code 2',o.get('reason','')); continue
    d=[(x['ra_deg']-o['ra'])*np.cos(np.radians(o['dec']))*3600,(x['dec_deg']-o['dec'])*3600]; D[o['image']]=dict(d=d,rms2=[x['rms_ra'],x['rms_dec']],sn2=x['sn'],width2=x['width_ratio'],flags=x['flags'],note=x['note']); s=o['rms']; bad=s and (max(map(abs,d))>.1 or max(abs(d[0])/s[0],abs(d[1])/s[1])>2)
    print(o['image'],x['band'],'%+.3f %+.3f'%tuple(d),s and '(err %.3f %.3f; code2 %.3f %.3f)'%(*s,x['rms_ra'],x['rms_dec']) or 'failed: '+o['reason'][:60],'S/N2 %.1f w2 %.2f±%.2f'%(x['sn'],x['width_ratio'],x['width_err']),x['flags'],x['note'][:100],'<<<' if bad else '')
print('not measured',B['not_measured']); json.dump(D,open(W+'cmp.json','w'),indent=1)

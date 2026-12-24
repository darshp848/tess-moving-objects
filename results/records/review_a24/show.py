import json
for r in json.load(open('cut.json')):
    if r.get('status')!='ok': print(r); continue
    print(r['image'],r['id'],r['lay'],r['filt'],r['exptime'],'fwhm %.2f'%r['fwhm_arcsec'],'tie n %d off %s sc %s'%(r['n_tie'],r['tie_offset'],r['tie_scatter']),'SN %.1f dE %+.3f dN %+.3f'%(r['sn'],r['dE'],r['dN']),'mag %s zp_n %s depth5 %s'%(r.get('mag') and round(r['mag'],2),r.get('zp_n'),r.get('depth5') and round(r['depth5'],2)),'pr %.2f ctl %.3f'%(r['peak_ratio_2sg'],r['control_frac_ge_sn']),'cat3',r['dr10_catalogue_within_3arcsec'],'| others:',[(o['image'],o['filt'],round(o['sn_at_place'],1),round(o['sn'],1),o.get('depth5') and round(o['depth5'],1)) if o['status']=='ok' else o['status'] for o in r['others']])

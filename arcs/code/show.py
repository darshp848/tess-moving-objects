import json,sys
for f in sys.argv[1:]:
    for q in sorted(json.load(open(f)),key=lambda q:(q['obj'],q['utc'])): print(q['obj'],q['utc'],q['image_filename'][-40:].replace('.fits.fz',''),q['ccdname'],q['filter'],'%.0fs'%q['exptime'],'%.0f,%.0f'%(q['x'],q['y']),'fw %.1f'%(q['fwhm']*(.262 if q['camera']=='decam' else .26 if q['camera'][:3]=='mos' else .454)),'dep %.1f'%(q.get('galdepth') or q.get('psfdepth') or 0),int(q.get('ccd_cuts') or 0),'%.2f'%q['dmag'])

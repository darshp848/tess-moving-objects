import json,glob,os,numpy as np,csv
W='/tmp/w/A2_c1/'; L=lambda f:json.load(open(W+f)) if os.path.exists(W+f) else []
oth=sum([L(f'oth2.out{i}') for i in range(4)],[]); ast=L('ast.json'); stack=L('stack.json') or {}
notes=L('notes.json') or []
AR='https://www.legacysurvey.org/viewer/image-data/ls-dr10/decam-%s/'
M={'D18a':('c4d_180902_061924 z',AR%'767967-N1','2014B-0404',767967),'D18b':('c4d_181013_032906 r',AR%'783054-N19','2014B-0404',783054),'D18c':('c4d_181015_015027 z',AR%'783549-S30','2014B-0404',783549),
'D23':('c4d_231025_031208 i','NOIRLab c4d_231025_031208_ooi_i_v1.fits.fz ext 2 (copy: branch archive-hunt, results/archive/noirlab/)','2019A-0305',1250190),'D24':('c4d_241109_023556 i','NOIRLab c4d_241109_023556_ooi_i_v1.fits.fz ext 51 (copy: branch archive-hunt, results/archive/noirlab/)','2019A-0305',1339336)}
for b in 'griz':
    for s,(r,c,f) in dict(S0=(8116,3,35),S1=(8142,1,33)).items(): M[s+b]=(f'SDSS run {r} camcol {c} field {f} band {b}',f'https://dr17.sdss.org/sas/dr17/eboss/photoObj/frames/301/{r}/{c}/frame-{b}-{r:06d}-{c}-{f:04d}.fits.bz2','SDSS stripe 70' if s=='S0' else 'SDSS',f'{r}-{c}-{f}-{b}')
NT=dict(W84='UTC. Header DATE-OBS (UTC start of this exposure) + EXPTIME/2. OPENSHUT within 0.12 s of it. Shutter travel not added (under 1 s, under 0.001 arcsec here).',
**{'645':'Drift scan. Header TAI = reading of row 0 of this frame of this band. The object row is read C_OBS (26.322 ms) x row later; its light was gathered in the 53.907 s before. Middle = TAI + row x C_OBS - 26.954 s - 34 s (TAI minus UTC, 2009) = passage of the middle of the chip of this band.'})
P=[];X=[]
order=['D18a','D18b','D18c','D23','D24']+[s+b for s in('S0','S1') for b in 'rizg']+[r['image'] for r in csv.DictReader(open('/home/user/tess-moving-objects/mpc/inputs/A2_exposures.csv')) if 'wrp' in r['image']]
for n in order:
    o=L(f's/{n}.json'); im,url,prog,ex=M.get(n,(n,None,None,None))
    if not o: X.append(dict(image=im,reason='not measured (yet)')); continue
    if n not in M: e=o.get('ps1hdr',{}); url=f"https://ps1images.stsci.edu/rings.v3.skycell/{n[:4]}/{n[5:8]}/rings.v3.skycell.{n}.fits"; prog=o.get('program') or 'PS1 3PI'; ex=o.get('expnum')
    b=o['band']; fl=.040 if b=='g' else .020; tag=n if n not in M or n[0]=='D' else n[:2]; ON=[q for q in oth if q.get('tag')==tag and 'error' not in q and q.get('lim5')]
    on=[dict(image='c4d DECam '+q['key'],band=q['band'],date=q['date'],sn=round(q['sn_max_1as'],2),expected_sn=round(q['expected_sn'],1),depth_ok=bool(q['expected_sn']>=5)) for q in ON]; clean=len({q['date'][:10] for q in on if q['depth_ok'] and q['sn']<3.5}); dirty=[q for q in on if q['depth_ok'] and q['sn']>=3.5]
    if 'nodata_px' in o: o['edge_px']=min(o['edge_px'],o['nodata_px'])
    lo,hi=(.7,1.4)
    if o['sn']<8: lo,hi=min(lo,o['width_range95'][0]),max(hi,o['width_range95'][1])
    st=None
    for k in stack:
        if k[:20]==im[:20] or (tag in('S0','S1') and k.startswith('SDSS run '+('8116' if tag=='S0' else '8142'))): st=stack[k]
    near=[s for s in (st or []) if s['dist']<max(1.5*o['fwhm'],1.5)]
    fw=o['fwhm']/dict(W84=.262,F51=.25)[o['stn']] if o['stn']!='645' else o['fwhm']/.396
    nb=o['neighbour']; blend=nb['flux_ratio']>.1 and nb['sigma']>3.5
    C={1:dict(ok=o['sn']>=5,sn=round(o['sn'],2),n_blank=o['n_blank'],dist_from_listed_arcsec=round(float(np.hypot(o['off_E'],o['off_N'])),3)),2:dict(ok=bool(lo<=o['width_ratio']<=hi),width_ratio=round(o['width_ratio'],3),allowed=[round(lo,3),round(hi,3)]),
     3:dict(ok=bool(clean>=2 and not dirty),clean_deep_nights=clean,nights_with_light=dirty),4:dict(ok=bool(not blend and not near),in_image_neighbour_flux_ratio=round(nb['flux_ratio'],3),in_image_neighbour_sigma=round(nb['sigma'],2),ps1_stack_sources_within_1p5_fwhm=len(near) if st is not None else None),
     5:dict(ok=bool(o['edge_px']>=max(10,3*fw) and o['masked_in_core']==0),edge_px=round(o['edge_px'],1),masked_pixels_within_1_fwhm=o['masked_in_core'],mask_bits_seen=o.get('mask_bits_core'),mask_available=o['stn']=='F51' or n in('D18a','D18b','D18c')),6:dict(ok=o['max_core_sigma']<=5,max_residual_sigma=round(o['max_core_sigma'],2))}
    ok=all(c['ok'] for c in C.values()); z=o['zp']; mag=me=nph=None
    if z and z[2]>=8 and o['sn']>=5: mag=round(z[0]-2.5*np.log10(o['flux']),3); me=round(float(np.hypot(1.0857/o['sn'],z[1]/z[2]**.5+.01)),3); nph=z[2]
    r=dict(image=im,stn=o['stn'],start_utc=o['start']+'Z',exptime_s=o['exptime'],utc_mid=o['mid']+'Z',time_note=o.get('time_note') or NT.get(o['stn']),ra_deg=o['ra_deg'],dec_deg=o['dec_deg'],centroid_ra=o['centroid_ra'],centroid_dec=o['centroid_dec'],tie_ra=o['tie'][0],tie_dec=o['tie'][1],floor=fl,rms_ra=float(np.sqrt(o['centroid_ra']**2+o['tie'][0]**2+fl**2)),rms_dec=float(np.sqrt(o['centroid_dec']**2+o['tie'][1]**2+fl**2)),sn=round(o['sn'],2),width_ratio=round(o['width_ratio'],3),band=b,mag=mag,mag_err=me,n_phot=nph,program=prog,expnum=ex,n_gaia=o['n_gaia'],gaia_rms_ra=o['g_rms'][0],gaia_rms_dec=o['g_rms'][1],plate_order=o['order'],plate_loo_arcsec=o['loo'],edge_px=round(o['edge_px'],1),fwhm_arcsec=round(o['fwhm'],3),chip=o['chip'],x=o['x_image'],y=o['y_image'],n_planted=o['n_planted'],planted_lost=o['planted_lost'],archive_url=url,other_nights=on,clauses=C,note=o.get('note',''))
    r['pass']=ok
    if ok: P.append(r)
    else: X.append(dict(image=im,reason='fails clause '+', '.join(str(k) for k,c in C.items() if not c['ok'])+': '+'; '.join(f'{k}: {c}' for k,c in C.items() if not c['ok']),measurement=r))
J=dict(object='A2',code='code 1',written_utc=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat()[:19]+'Z',positions=P,excluded=X,asteroids=ast,notes=notes)
f='/home/user/tess-moving-objects/mpc/work/A2_code1.json'; json.dump(J,open(f+'.t','w'),indent=1,default=float); os.rename(f+'.t',f)
print(len(P),'pass',len(X),'excluded')
for r in P+[x['measurement'] for x in X if 'measurement' in x]: print('PASS' if r['pass'] else 'fail',r['image'][-32:],r['utc_mid'][:23],'%.7f %+.7f'%(r['ra_deg'],r['dec_deg']),'%.3f %.3f'%(r['rms_ra'],r['rms_dec']),'SN',r['sn'],'w',r['width_ratio'],r['band'],r['mag'],r['mag_err'],'fw',r['fwhm_arcsec'],'o',[(q['sn'],q['expected_sn']) for q in r['other_nights']],[k for k,c in r['clauses'].items() if not c['ok']],'ngaia',r['n_gaia'],'ord',r['plate_order'])

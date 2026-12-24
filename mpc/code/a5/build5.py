"""Writes mpc/A5.json and mpc/A5_W84.psv from the measurements; orbit, nights left out in turn, comparison with code 2."""
from orb import *; import os; MP=P0+'/../'
EXC={'c4d_150308_025451':'R3 cannot be met','c4d_150308_025752':'R3 cannot be met'}
A=rd(); M=[m for m in A if m['image'] not in EXC]; B={p['image']:p for p in json.load(open(MP+'code2/A5.json'))['positions']}
x,C,r,c2=go(M,X0); q=r.reshape(2,-1); n=len(M); E=el(x); Er=O.elerr(x,C,300); res=np.array([[q[0,i]*m['e_ra'],q[1,i]*m['e_dec']] for i,m in enumerate(M)]); rms=float(np.sqrt((res**2).mean()))
def off(xx,ms): jd,OB=O.setup(np.array([m['mjd_mid'] for m in ms])); p=O.pred(xx,jd,OB); return [((m['ra']-a[0])*np.cos(np.radians(a[1]))*3600,(m['dec']-a[1])*3600) for m,a in zip(ms,p)]
night=lambda m:m['image'][4:10]; NS=sorted({night(m) for m in M}); loo={}
for k in NS:
    y,Cy,*_=go([m for m in M if night(m)!=k],x); S_=np.random.default_rng(3).multivariate_normal(y,Cy,40); ms=[m for m in M if night(m)==k]; d=off(y,ms); jd,OB=O.setup(np.array([ms[0]['mjd_mid']])); z=np.array([O.pred(s,jd,OB)[0,:2] for s in S_]); loo[k]=dict(offsets=[[round(float(v),3) for v in a] for a in d],orbit_error=[round(float(z[:,0].std()*3600*np.cos(np.radians(ms[0]['dec']))),3),round(float(z[:,1].std()*3600),3)]); print(k,loo[k],flush=True)
ex15=[m for m in A if m['image'] in EXC]; o15=off(x,ex15); jd,OB=O.setup(np.array([ex15[0]['mjd_mid']])); z=np.array([O.pred(s,jd,OB)[0,:2] for s in np.random.default_rng(3).multivariate_normal(x,C,60)]); e15=(z.std(0)*3600).tolist(); print('2015 against the orbit without it',o15,'orbit error',e15)
x2,CC,r2,c22=go(A,X0); print('with 2015',el(x2),O.elerr(x2,CC,100),c22)
# distances at the exposures for H
jd,OB=O.setup(np.array([m['mjd_mid'] for m in M])); pr=O.pred(x,jd,OB); H=[]
for m,p,j,ob in zip(M,pr,jd,OB):
    a,d=np.radians(p[:2]); v=ob+p[2]*np.array([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]); rh=np.linalg.norm(v-O.S[0,10].compute(j)/O.AU); m['H']=m['mag']-5*np.log10(rh*p[2]); m['delta']=p[2]; m['rh']=rh
bm={b:(round(float(np.average([m['mag'] for m in M if m['band']==b],weights=[m['mag_err']**-2 for m in M if m['band']==b])),2),round(float(np.average([m['H'] for m in M if m['band']==b],weights=[m['mag_err']**-2 for m in M if m['band']==b])),2),sum(m['band']==b for m in M)) for b in 'grz'}; print('mean mag, H without phase term',bm); P=[]; L=[]
for i,m in enumerate(M):
    b=B[m['image']]; cd=np.cos(np.radians(m['dec'])); bd=m['band'] if m['band'] in 'griz' and m['band']!='V' else None
    t=Time(round((m['mjd_mid']-np.floor(m['mjd_mid']))*86400,3)/86400+0,format='mjd'); tt=Time(m['utc_mid'],scale='utc'); tt.precision=3; utc=tt.isot+'Z'
    P.append(dict(image=m['image'],stn='W84',utc_mid=utc,ra_deg=round(m['ra'],7),dec_deg=round(m['dec'],7),rms_ra=round(m['e_ra'],3),rms_dec=round(m['e_dec'],3),sn=round(m['sn'],1),mag=round(m['mag'],2) if bd else None,mag_err=round(max(m['mag_err'],.01),2) if bd else None,band=bd,exptime_s=m['exptime'],program=m['propid'],expnum=int(m['expnum']),n_gaia=m['tie']['all']['n'],code2_dra=round((b['ra_deg']-m['ra'])*cd*3600,3),code2_ddec=round((b['dec_deg']-m['dec'])*3600,3),res_ra=round(float(res[i,0]),3),res_dec=round(float(res[i,1]),3),filter=m['filter'].split()[0],chip=m['id'],width_ratio=round(m['width'],2),chi2=round(m['chi2'],2),edge_px=round(m['edge']),centroid_err=[round(max(a,c),3) for a,c in zip(m['cen_inj'],m['cen_fit'])],tie_err=[round(m['tie']['all']['eE'],4),round(m['tie']['all']['eN'],4)],floor=m['floor'],gaia_scatter=[round(m['tie']['all']['rmsE'],3),round(m['tie']['all']['rmsN'],3)],mag_ps1_stars=m['n_ps1'] if bd else None))
    p=P[-1]; mg='%.2f|%.2f|P%s|PS1_DR2'%(p['mag'],p['mag_err'],bd) if bd else '|||'
    L.append(f"|TMOA05|{m['image']}|CCD|W84|{utc}|{p['ra_deg']:.7f}|{p['dec_deg']:+.7f}|{p['rms_ra']:.3f}|{p['rms_dec']:.3f}|Gaia3|{mg}|{m['exptime']:.0f}|{m['propid']} expnum {int(m['expnum'])}"+('' if bd else ' VR filter, no magnitude'))
ex=[dict(image='c4d_191113_083749',reason='R5: the source is 11 px from the chip edge, inside the band of flagged edge pixels. A source is visible, not measurable.')]
for m,o in zip(ex15,o15):
    b=B[m['image']]; ex.append(dict(image=m['image'],reason='R3: only one other night (2016-03-03, raw VR image) could be opened at this sky place; it is empty there (S/N 1.3 where a fixed source would give 15). The rule asks for two nights. All other rules pass.',measured=dict(utc_mid=m['utc_mid'],ra_deg=round(m['ra'],7),dec_deg=round(m['dec'],7),rms_ra=round(m['e_ra'],3),rms_dec=round(m['e_dec'],3),sn=round(m['sn'],1),expnum=int(m['expnum']),program=m['propid'],offset_from_orbit=[round(float(v),3) for v in o],orbit_error=[round(v,3) for v in e15],code2=[round((b['ra_deg']-m['ra'])*np.cos(np.radians(m['dec']))*3600,3),round((b['dec_deg']-m['dec'])*3600,3)] if b else None)))
ex+=[dict(image='ZTF, seasons 2018 to 2025',reason='sums of many images; no single image reaches S/N 5'),dict(image='Mt Lemmon (G96, I52), 45 nights 2020 to 2026',reason='sums of about four images a night; single images not reported'),dict(image='TESS sectors 7, 34, 61',reason='sums over weeks; compared with the orbit, not reported')]
json.dump(dict(object='A5',trkSub='TMOA05',written_utc=Time.now().isot[:19]+'Z',status='prepared only; nothing was sent to anyone; no astronomer has checked this',orbit=dict(elements={k:round(float(v),6) for k,v in E.items()},formal_errors={k:float('%.2g'%v) for k,v in Er.items()},epoch_jd_tdb=O.T0,scale='heliocentric, J2000 ecliptic; positions alone, no TESS',rms_arcsec=round(rms,3),chi2=round(float(c2),1),dof=2*n-6,arc=[P[0]['utc_mid'][:10],P[-1]['utc_mid'][:10]],barycentric_icrf_state_au_aud=[float(v) for v in x],H_no_phase_term={b:bm[b][1] for b in bm},nights_left_out=loo),positions=P,excluded=ex),open(MP+'A5.json','w'),indent=1)
hd=f"""# version=2022
# observatory
! mpcCode W84
! name Cerro Tololo-DECam
# submitter
! name [submitter]
# measurers
! name [submitter]
# telescope
! name Blanco 4m
! design Reflector
! aperture 4.0
! detector CCD
! pixelScale 0.263
# comment
! line DRAFT. Not submitted. Archival DECam images, NOIRLab, {len(NS)} nights, 2016 to 2023.
! line One orbit fits all positions. Times are mid-exposure.
! line Also seen in TESS images (Sectors 7, 34 and 61).
! line Nights with a single position: these are archival images and cannot be repeated.
! line Search, measurements and checks were done with AI tools.
! line All code, measurements and checks: https://github.com/darshp848/tess-moving-objects
permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks
"""
open(MP+'A5_W84.psv','w').write(hd+'\n'.join(L)+'\n'); print({k:round(float(v),5) for k,v in E.items()},{k:float('%.2g'%v) for k,v in Er.items()}); print('n',n,'nights',len(NS),'rms %.3f chi2 %.1f max sig %.1f'%(rms,c2,abs(q).max())); [print(p['image'],p['utc_mid'],p['res_ra'],p['res_dec'],p['code2_dra'],p['code2_ddec'],p['mag'],p['width_ratio']) for p in P]

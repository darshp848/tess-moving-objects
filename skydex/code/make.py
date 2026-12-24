"""Make all frames, frames.json and contact_sheet.png.  SKYDEX_CACHE=<folder> python3 make.py"""
import sys,math; from lib import *
from astropy.time import Time; from PIL import ImageDraw
L10,L11,N9='ls-dr10','ls-dr11','ls-dr9-north'
# frame file, object, layer, image id, RA, Dec, S/N in the records, where place and S/N come from, [partner layer, partner id]
P3='assistant/report/signal3_positions.psv (main); results/followup/peak3_final.md (lead)'; FU='results/followup/'
F=[('a1_20170316','A1',L10,'decam-630796-N5',194.7307108,24.7093856,14.5,P3,None),
('a1_20170329','A1',L10,'decam-634868-N6',194.4788057,24.8280315,10.5,P3,None),
('a1_20180214','A1',L10,'decam-721226-S4',196.5537455,23.8041642,14.7,P3,None),
('a1_20210220','A1',L10,'decam-966793-N21',200.5376837,22.1665864,20.4,P3,(L10,'decam-977061-S15')),
('a1_20210601','A1',L10,'decam-1003721-N18',198.8009275,22.6974046,15.6,P3,(L10,'decam-980061-S24')),
('a1_20240401','A1',L11,'decam-1285454-N21',203.9334246,20.7709538,16.3,P3,None),
('a2_20181013','A2',L10,'decam-783054-N19',8.389091,22.408308,20.5,FU+'s0017_1_3_955_1606_single_nights.md (archive-hunt)',(L10,'decam-677759-S30')),
('a5_20200317','A5',L11,'decam-943708-N24',113.839974,5.112343,19.3,FU+'s0007_1_4_784_1742.md (fable-followup)',(L11,'decam-929466-N16')),
('a11_20181103','A11',L10,'decam-790272-S23',34.29851,31.97801,16.9,FU+'s0018_867_1974.md (survey-e)',(L10,'decam-790582-S23')),
('a13_20171123','A13','cadc','cfht-2229465-ccd22',114.2889670,41.0344828,36.9,'identity2/results/A13_cfht.json (identity-2)',(N9,'90prime-77980087-CCD1')),
('a14_20181214','A14',N9,'90prime-84660056-CCD3',94.573309,48.04837,16.6,FU+'n1_orbit.json (lead)',(N9,'90prime-84640022-CCD3')),
('a19_20180312','A19',L10,'decam-729421-S1',155.10368,-13.68705,21.7,FU+'review_e2.md (survey-e)',(L10,'decam-817033-S16')),
('a24_20230717','A24',L11,'decam-1222544-N15',348.718389,-23.483786,18.6,FU+'m_pairA.md (survey-m)',(L11,'decam-1254623-N14')),
('a27_20161002','A27',L10,'decam-579897-S25',13.704563,-15.461952,28.0,FU+'s0003_1_1_2023_1984_ground.md (survey-c)',(L10,'decam-770090-S23')),
('a32_20210301','A32',L10,'decam-970178-N18',189.34166,-30.44750,22,FU+'s0037_1216_995.md (survey-e)',(L10,'decam-970416-S23'))]
NOTE=json.load(open('notes.json')) if os.path.exists('notes.json') else {}
ST={'decam':'W84','90prime':'V00','cfht':'T14'}
def fetch(lay,i,ra,dec):
    cam,num,ccd=i.split('-')
    if lay=='cadc':
        f=D+f'{i}.cadc.fits'
        if not os.path.exists(f):
            b=get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',dict(ID=f'cadc:CFHT/{num}p.fits.fz',CIRCLE=f'{ra:.5f} {dec:.5f} 0.04')); open(f,'wb').write(b)
        h=fits.open(f)[ccd]; H=h.header; return h.data.astype(float),WCS(H),dict(archive_image=f'{num}p.fits.fz [{ccd}]',archive='CADC, CFHT MegaCam',filter='r',exptime_s=round(H['EXPTIME'],3),mjd=H['MJD-OBS'])
    a,h,w=load(lay,i)
    e=[x for x in exposures(ra,dec,[lay]) if x['id']==i]
    if e: e=e[0]; m=Time(e['start']).mjd; n=e['file']; x=e['exptime']; fl=e['filt']
    elif num=='1285454': m,n,x,fl=Time('2024-04-01T04:16:21.138').mjd,'c4d_240401_041621',90.,'i'   # not in the viewer's list; start time = middle in signal3_positions.psv minus 45 s
    else: raise RuntimeError('no exposure entry '+i)
    return a,w,dict(archive_image=n+f' [{ccd}]',archive=f'Legacy Surveys viewer, image-data/{lay}/{i} (calibrated single CCD)',filter=fl,exptime_s=x,mjd=m)
def stars(a,w,x0,y0,ps):
    """clear, unsaturated, star-like peaks, nearest to the object first; only for the depth check. Single hot pixels and cosmic rays are left out: the 8 pixels around the peak must hold 25 to 85% of its height."""
    from scipy.ndimage import maximum_filter,uniform_filter
    m,s=noise(a,x0,y0); b=np.nan_to_num(a-m); nb=(uniform_filter(b,3)*9-b)/8/np.where(b>0,b,1); lo=.25
    y,x=np.where((b==maximum_filter(b,15))&(b>12*s)&(b<400*s)&(nb>lo)&(nb<.85)); r=np.hypot(x-x0,y-y0)*ps; k=(r>3)&(r<400)&(x>40)&(y>40)&(x<a.shape[1]-40)&(y<a.shape[0]-40); o=np.argsort(r[k]); return x[k][o],y[k][o]
def win(a,x,y,ps,fw=1.2):
    m,s=noise(a,x,y,60); x0,y0=int(round(x)),int(round(y)); r=int(4/ps); q=a[y0-r:y0+r+1,x0-r:x0+r+1]
    if q.shape!=(2*r+1,2*r+1): return np.nan
    Y,X=np.mgrid[-r:r+1,-r:r+1]; g=np.exp(-((X-x+x0)**2+(Y-y+y0)**2)/2/(fw/2.355/ps)**2); return ((q-m)*g).sum()/np.sqrt((g*g).sum())/s
def depth(a,w,b,v,ra,dec,p1,p2):
    """median S/N ratio partner/main of the same stars: what the object would reach in the partner at equal brightness (colour not corrected)"""
    x0,y0=[float(z) for z in w.all_world2pix(ra,dec,0)]; x,y=stars(a,w,x0,y0,p1); r,d=w.all_pix2world(x,y,0); X,Y=v.all_world2pix(r,d,0,quiet=True); o=[]
    for i in range(len(x)):
        if 40<X[i]<b.shape[1]-40 and 40<Y[i]<b.shape[0]-40:
            u=win(a,x[i],y[i],p1); t=win(b,X[i],Y[i],p2)
            if u>40: o.append(t/u)
        if len(o)>=40: break
    return (float(np.nanmedian(o)),len(o)) if len(o)>4 else (None,len(o))
R=[];IM=[]
for nm,ob,lay,i,ra,dec,sn,src,pt in F:
    a,w,q=fetch(lay,i,ra,dec); m0=measure(a,w,ra,dec)
    for role in ('object','empty') if pt else ('object',):
        if role=='object': A,W,Q,fn,iid=a,w,q,nm+'.webp',i
        else: A,W,Q=fetch(*pt,ra,dec); fn=nm+'_empty.webp'; iid=pt[1]
        g,c=cut(A,W,ra,dec); size=save(g,'../assets/'+fn); m=measure(A,W,ra,dec)
        x,y=[float(z) for z in W.all_world2pix(ra,dec,0)]
        e=dict(file='assets/'+fn,object=ob,role=role,archive_image=Q['archive_image'],archive=Q['archive'],station=ST[iid.split('-')[0]],utc_mid=Time(Q['mjd']+Q['exptime_s']/172800,format='mjd').isot+'Z',filter=Q['filter'],exptime_s=Q['exptime_s'],sn=sn if role=='object' else None,ra_deg=ra,dec_deg=dec,crosshair=[.5,.5],width_arcsec=WIDTH,source=src,
          check=dict(source_offset_E_N_arcsec=[m['dE'],m['dN']] if role=='object' else None,simple_sn_at_crosshair=m['sn_place'],highest_simple_sn_within_1p5_arcsec=m['sn_peak'],off_chip_fraction=round(c['off_chip'],3)),bytes=size)
        if role=='empty':
            e['empty_partner_of']='assets/'+nm+'.webp'; f,n=depth(a,w,A,W,ra,dec,m0['scale'],m['scale']); e['check'].update(simple_sn_object_would_have=None if f is None else round(f*m0['sn_place'],1),stars_used=n)
        if NOTE.get(fn): e['note']=NOTE[fn]
        R.append(e); IM.append(g); print(fn,e['utc_mid'],e['filter'],e['exptime_s'],e['check'],size,flush=True)
json.dump(dict(made_with='skydex/code/make.py',orientation='North up, East left',size_px=[N,N],crosshair='[x, y] from the top left, 0 to 1',grey_scale=f'dark sources on light sky; linear from sky {LO:+g} (white) to sky {HI:+g} (black) times the noise per pixel of that image; the same rule for every frame',resampling='cubic spline to 0.0469 arcsec per pixel; no masking, no other smoothing, no retouching',sn='from the notes named in "source"; the "simple" values in "check" come from one Gaussian window of 1.2 arcsec and are usually higher',status='No astronomer has checked these objects. None has an official designation that we know of.',frames=R),open('../frames.json','w'),indent=1)
W=6; C=310; S=Image.new('L',(W*C,((len(R)-1)//W+1)*(C+48)),255); d=ImageDraw.Draw(S)
for k,(e,g) in enumerate(zip(R,IM)):
    x,y=k%W*C,k//W*(C+48); S.paste(Image.fromarray(g).resize((C-6,C-6),Image.LANCZOS),(x,y+44))
    d.text((x+2,y+2),f"{e['object']} {'EMPTY PARTNER' if e['role']=='empty' else 'OBJECT  S/N '+str(e['sn'])}\n{e['archive_image'][:40]}\n{e['utc_mid'][:19]} {e['filter']} {e['exptime_s']:g} s {e['station']}",fill=0)
S.quantize(16).save('../contact_sheet.png',optimize=True)   # 16 greys, to stay under 1 MB
print(os.path.getsize('../contact_sheet.png'))

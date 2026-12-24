# combine per-asteroid rows into A19.json, A27.json, A32.json
import json,os,glob,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(D+'/exp.json'))
F=dict(A19='729408 729409 729420 729421 815947 816646 817040 817041 823875 928666',A27='505977 505980 579897 579898 579899 764661 764662 768479 768480 770111 770112 770122 770123 770662 770663 901823 948378 956302 956618 956629',A32='742574 817176 817177 817365 827105 872542 970178 970416')
def why(r):
  if 'fail' in r: return r['fail']
  if not(35<r['x']<2011 and 35<r['y']<4059): return 'within 35 pixels of the chip edge'
  s=r['sn']; f=r['flag']; w=[x for x in f if x in('off>0.15','sat','star','badpix','faint')]
  if r['chi']>3+(0.01*s)**2: w.append(f"bad fit chi2 {r['chi']}")
  e=r['dt_err_s']*r['rate_arcsec_per_h']/3600
  if abs(r['d_across'])>4*e: w.append(f"across offset {r['d_across']} arcsec")
  return '; '.join(w)
def comb(L):
  a=np.array([(r['dt_s'],r['dt_err_s']) for r in L]); w=1/a[:,1]**2; m=(a[:,0]*w).sum()/w.sum(); e=w.sum()**-.5
  c=float((((a[:,0]-m)/a[:,1])**2).sum()/max(1,len(a)-1)); return m,e*max(1,c**.5),c
if __name__=='__main__':
  al=[];ac=[];AL=[]
  for k,v in F.items():
    out=[]
    for n in v.split():
      e=E[n]; rows=[r for f in sorted(glob.glob(f'{D}/m2/decam-{n}-*.json')) for r in json.load(open(f))]
      good=[r for r in rows if not why(r)]; bad=[(r['name'],r['chip'],why(r)) for r in rows if why(r)]
      o=dict(expnum=int(n),image=e['chip'],utc_mid=e['mid'],asteroids=[{q:r[q] for q in('name','V','chip','ra','dec','d_along','d_across','rate_arcsec_per_h','dt_s','dt_err_s')}|dict(snr=r['sn'],n_gaia=r['nlocal'],orbit_1sigma_arcsec=r['orb1s'],pixel=[r['x'],r['y']]) for r in good],dt_s=None,dt_err_s=None,detectable_3sigma_s=None,openshut_minus_dateobs_s=round(e['open'],3),mjdend_mid_minus_mid_s=round(e['mjdmid'],3),openshut_mid_minus_mid_s=round(e['open'],3),exptime_s=e['ex'],band=e['filt'],rejected=[dict(name=a,chip=b,why=c) for a,b,c in bad],note='')
      if good:
        m,er,c=comb(good); o.update(dt_s=round(float(m),2),dt_err_s=round(float(er),2),detectable_3sigma_s=round(float(3*er),1)); o['note']=f'{len(good)} asteroids, reduced chi2 {c:.2f}'+(' (error scaled up)' if c>1 else '') if len(good)>1 else '1 asteroid only'
        for r in good: s=r['dt_err_s']*r['rate_arcsec_per_h']/3600; al.append(r['d_along']/s); ac.append(r['d_across']/s)
      else: o['note']='no usable asteroid measured'
      if abs(e['open'])>1: o['note']+='; OPENSHUT is %.2f s before DATE-OBS'%-e['open']
      if o['dt_err_s'] and o['dt_err_s']>3: o['note']+='; weak test'
      if good and all(r['orb1s']>0.02 for r in good): o['note']+='; orbits of these asteroids are only known to 0.02-0.07 arcsec (1 sigma), errors lie mostly along the motion'
      if o['dt_s'] is not None and abs(o['dt_s']-0.52)>3*o['dt_err_s']: o['note']+='; differs by more than 3 sigma from the 0.5 s expected from the shutter'
      o['shutter_note']='dt_s is against DATE-OBS+EXPTIME/2 with no shutter correction; DES (arXiv 1811.10724 sec 4.4) adds 0.525 s; chip-dependent part up to about 0.5 s not applied'
      out.append(o); AL.append((k,n,o['dt_s'],o['dt_err_s'],e['open'],e['filt'])); print(k,n,e['filt'],e['ex'],'dt',o['dt_s'],'+-',o['dt_err_s'],'n',len(good),'open',o['openshut_minus_dateobs_s'],[r['dt_s'] for r in good],'|',o['note'],bad and [(b[1][13:],b[2]) for b in bad])
    json.dump(out,open(f'{D}/{k}.json','w'),indent=1)
  print('across/err: mean %.2f std %.2f n %d'%(np.mean(ac),np.std(ac),len(ac)))
  U=[a for a in AL if a[2] is not None]
  def st(L,t):
    a=np.array([(x[2],x[3]) for x in L]); w=1/a[:,1]**2; m=(a[:,0]*w).sum()/w.sum(); print('%-22s n %d mean %.2f +- %.2f  chi2 about mean %.1f  chi2 about 0.52: %.1f'%(t,len(a),m,w.sum()**-.5,(((a[:,0]-m)/a[:,1])**2).sum(),(((a[:,0]-.52)/a[:,1])**2).sum()))
  st(U,'all')
  for k in F: st([x for x in U if x[0]==k],k)
  st([x for x in U if x[4]<-1],'OPENSHUT -1.5 s'); st([x for x in U if x[4]<-1 and x[5]=='r'],' of these r'); st([x for x in U if abs(x[4])<.3],'OPENSHUT within 0.2')

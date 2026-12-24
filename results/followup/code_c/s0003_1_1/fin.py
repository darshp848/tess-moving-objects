from pk import *
R='/home/user/tess-moving-objects/results/followup/'; s=json.load(open(W+'final_P.json')); G=[(d['mjd'],d['ra'],d['dec'],float(np.hypot(d['perr'],.05)),'decam') for d in s]; z=np.load(W+'fitP5.npz')
p,C,c2,r=fit(G,z['p'],tr=False,lab='ground only'); q=[D.white(D.pred(p)-D.Y)]; print('TESS track against the ground-only orbit, sigma (E,N place; E,N speed):',np.round(q[0],2))
for nm,sel in (('2020',lambda t:t>59000),('2015 and 2016',lambda t:t<58000)):
    g=[x for x in G if not sel(x[0])]; h=[x for x in G if sel(x[0])]; p2,C2,_,_=fit(g,z['p'],tr=False,quiet=True)
    for x,o in zip(h,pred(draw(p2,C2),[x[0] for x in h],mid=p2)): d=np.array([(x[1]-o[0])*np.cos(np.radians(x[2])),x[2]-o[1]])*3600; print('  without',nm,'%.3f'%x[0],'meas-pred',d.round(2),'sd',np.sqrt(np.diag(o[2])).round(2),'chi2 %.2f'%(d@np.linalg.solve(o[2]+np.eye(2)*x[3]**2,d)))
e=[state(x)['el'] for x in draw(z['p'],z['C'],200)]; b=state(z['p'])
json.dump(dict(peak='S3 1-1 slow (2022.9, 1983.5)',epoch_jd_tdb=float(T0),note='osculating; fit to the TESS S3 track and 20 DECam images',state_bary_icrf_au_aud=b['bary'],elements_helio_ecl_J2000=b['el'],sigma={k:float(np.std([x[k] for x in e])) for k in b['el']},q_au=float(els(z['p'])['q'][0]),r_au=float(els(z['p'])['r'][0]),positions=[{k:d[k] for k in('image','chip','band','mjd','ra','dec','sn','mag','width','depth','m1','n')}|dict(sigma_arcsec=g[3]) for d,g in zip(s,G)]),open(R+'s0003_1_1_2023_1984_orbit.json','w'),indent=1)
for d in s: print('| %s %s | %.5f | %.6f | %.6f | %.2f | %.2f | %.1f |'%(d['image'],d['band'],d['mjd'],d['ra'],d['dec'],np.hypot(d['perr'],.05),d['mag'],d['sn']))

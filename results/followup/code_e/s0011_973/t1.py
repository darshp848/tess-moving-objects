from c11 import *
for s in (3.,6.,12.):
    S=c.cloud(11,tr(XT),n=4000,sig=s); e=S['el']; print('sig',s,'chi2min %.2f neff %.0f'%(S['chi_min'],S['neff']))
    for k in ('r','a','e','i','q'): print('  ',k,c.pc(e[k]))
    b=e['i']>90; print('  retro share',b.mean()); 
    for lab,m in (('pro',~b),('retro',b)):
        if m.sum()>5: print('  ',lab,{k:[round(float(x),2) for x in np.percentile(e[k][m],[5,50,95])] for k in 'raeiq'})
    jd=[2457000+S['t0']+d for d in (-40,-20,-13,0,13,20,40,80)]
    for j,(ra,de) in zip(jd,c.places(S,jd)):
        cc=np.cos(np.radians(np.median(de))); print('   %+5.0f RA %.4f Dec %.4f  sd E %.1f N %.1f'%(j-2457000-S['t0'],np.median(ra),np.median(de),3600*cc*ra.std(),3600*de.std()))

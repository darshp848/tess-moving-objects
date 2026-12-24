from mf import *
h,S=pickle.load(open(SC/'orbit_g2.pkl','rb')); C=f.Cloud(S,1500,-100,115)
for n,m,src,b in (('VST 0318 g',58560.38992,'32.044','g'),('VST 0313 r',58555.39218,'31.890','r'),('DECam 0227 i (fit)',58541.3918,'190227_092325','i'),('DECam 0215 g (fit)',58529.3215,'190215_074213','g')):
    ra,de,L,W=C.middle(m,'decam'); F=Frame(vst(SC/'vst'/f'IMG.{src}.fits',ra,de) if 'VST' in n else decam(src,ra,de),ra,de,b); r=measure(F,EXP[b]); print(n,round(ra,5),round(de,5),'region',round(L*60,1),round(W*60,1),'zp stars',F.nz,'sky',round(F.sb,2),'good',F.good.mean().round(2)); [print('    FWHM',k,v,'expected S/N from February',round({1.3:.065,5:.33,10:.58,15:.7}[k]/v['sA'],1)) for k,v in r.items()]

from ana import *
SP=setpos(); sh=(-.43,-.06); i=KS.index('c4d_180915_045813'); k=KS[i]; c=load(k)
for f in sorted(glob.glob(f'cut/{k}__*.npz')):
    I=Im(f,c,k)
    if not I.ok: continue
    F,E,B,Eb=I.maps(); x,y=I.bwd([SP[3,i,0]+sh[0]],[SP[3,i,1]+sh[1]])[0]; xi,yi=int(round(x)),int(round(y))
    if not(9<xi<2*H-9 and 9<yi<2*H-9): continue
    print(I.name,I.ccd,'fwhm %.2f'%I.fwhm,'raw/sigma'); print(np.round(I.d[yi-4:yi+5,xi-4:xi+5]/I.sig,0).astype(int) if '18091' in I.name or (F/E)[yi-2:yi+3,xi-2:xi+3].max()>4 else '', round(float((F/E)[yi-2:yi+3,xi-2:xi+3].max()),1))

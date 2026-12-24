from ap import *
h,S=pickle.load(open(SC/sys.argv[1],'rb')); C=f.Cloud(S,1500,-100,115)
for n,m,src,b in (('VST 0313 r',58555.39218,'31.890','r'),('VST 0318 g',58560.38992,'32.044','g'),('DECam 0227 i (in fit)',58541.3918,'190227_092325','i'),('DECam 0215 g (in fit)',58529.3215,'190215_074213','g'),('DECam 0715a z',58679.082,'190715_015718','z'),('DECam 0715b z',58679.0833,'190715_015919','z'),('DECam 0814 z',58709.0148,'190814_002000','z')):
    ra,de,L,W=C.middle(m,'decam')
    try:
        F=Frame(vst(SC/'vst'/f'IMG.{src}.fits',ra,de) if 'VST' in n else decam(src,ra,de),ra,de,b); r=F.test(name=n); print(n,round(ra,5),round(de,5),'95% region',round(L*60,1),round(W*60,1),json.dumps(r),flush=True); pickle.dump(F,open(SC/f'frame_{src}.pkl','wb'))
    except Exception as e: print(n,round(ra,5),round(de,5),'FAILED',type(e).__name__,str(e)[:150],flush=True)

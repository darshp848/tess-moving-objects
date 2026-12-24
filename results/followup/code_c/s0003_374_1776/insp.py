from tst import *; import io
for c in ('decam-493530-S2','decam-493531-S2'):
    b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{c}',timeout=120).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    h=fits.open(io.BytesIO(b))[-1]; a=np.array(h.data,'f4'); w=WCS(h.header); x,y=map(float,w.all_world2pix(23.835792,-7.187553,0)); X,Y=int(round(x)),int(round(y)); print(c,a.shape,'x %.1f y %.1f'%(x,y),'raw median',np.median(a[np.isfinite(a)]),'sd',1.48*np.median(abs(a-np.median(a)))); print(a[max(Y-6,0):Y+7,max(X-8,0):X+9].round(2))

import det,smcut
a,w,h=smcut.get('20180820113754-15',328.45,-41.02,.08); print(a.shape,det.calib(a,w,328.45,-41.02,'i'))
a,w,h=smcut.get('20180820113954-15',328.45,-41.02,.08); print(a.shape,det.calib(a,w,328.45,-41.02,'z'),h['ZPAPPROX'],h['QAFWHM'])

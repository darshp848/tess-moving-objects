import re,json,numpy as np,hscgeo,sys
src=hscgeo.src; D={}
for b in re.split(r'config\.detectorList\[(\d+)\] = ',src)[1:][1::2]:
    g=lambda k: re.search(k+r' = (.*)',b)[1]
    D[int(g(r'\.id'))]=dict(name=g(r'\.name').strip("'"),x=eval(g('offset_x'))/.015,y=eval(g('offset_y'))/.015,yaw=float(g('yawDeg')),nx=int(g('bbox_x1'))+1,ny=int(g('bbox_y1'))+1)
if __name__=='__main__':
    print(len(D),D[108],D[57])
    for fid,date in [('HSCA13650257','2018-01-11'),('HSCA13650210','2018-01-11'),('HSCA13650240','2018-01-11'),('HSCA13650290','2018-01-11'),('HSCA36165210','2025-05-05')]:
        h=hscgeo.hdr(fid,date); d=D[int(h['DET-ID'])]
        # centre of the science area in focal-plane pixels from the header
        cx=1072-float(h['CRPIX1']); cy=2120-float(h['CRPIX2']); print(fid,h['DET-ID'],'hdr centre %.0f %.0f'%(cx,cy),'camera.py %.0f %.0f yaw %.1f'%(d['x'],d['y'],d['yaw']),h['CD1_1'],h['CD1_2'],h['CD2_1'],h['CD2_2'],h['INST-PA'],h['NAXIS1'],h['NAXIS2'],h.get('T_XFLIP'),h.get('T_YFLIP'))

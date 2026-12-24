import pk
from pk import *; src=open(W+'code/loose.py').read().split('from pk import *; import requests')[1].split('C=dict(P=')[0]
def go(line,sector_id,objs):
    global D,T0
    tr=[dict(id=sector_id,sector=3,line=line)]; D=link.Data(tr); T0=D.t0; ns=dict(globals()); exec(src,ns)
    for n,e in objs: ns['scan'](n,e)
t=json.load(open('/home/user/tess-moving-objects/results/followup/s0003_374_1776_tracks.json')); t=t if isinstance(t,list) else t['tracks']
go(t[0]['line'],'x',[('KNOWN CASE GCT0204 list elements vs track of 2026 XB1',dict(a=39.43,e=.3081,i=15.629,node=99.834,peri=340.111)),('KNOWN CASE, our own elements',dict(a=39.2876,e=.30591,i=15.63431,node=99.65364,peri=341.22819))])

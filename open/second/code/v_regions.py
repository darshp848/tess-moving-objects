"""Counts of the search in other regions when the surroundings (12 arcsec) of every fixed source brighter than about G 18.5 are left out.
usage: v_regions.py DIR out.json"""
import sys,json,numpy as np; exec(open("v_search.py").read().split('if __name__')[0])
ex=binary_dilation(dm>60,iterations=12); inn&=~ex; out={}
vw,vn=np.arange(8,18.1,1),np.arange(0,9.1,1); m=json.load(open(sys.argv[2])); px,py=m["xy"][:2]
for name,(a,b) in dict(forward=(vw,vn),reversed_=(-vw,-vn)).items():
    bst,arg,sg=run(a,b); v=bst.copy()
    if name=="forward": v[np.hypot(xx-H-px,yy-H-py)<25]=-9
    cen=[(x,y) for x in range(-315,316,45) for y in range(-315,316,45) if np.hypot(x,y)>=120]; top=[float(v[np.hypot(xx-H-x,yy-H-y)<=60].max()) for x,y in cen]
    P=peaks(v,arg,5.5); out[name]=dict(area_share=round(float((bst>-9).mean()),3),regions=len(cen),max_sorted=[round(q,1) for q in sorted(top)[::-1][:12]],median=round(float(np.median(top)),2),regions_at_or_above_the_source=int(sum(q>=bst[int(py+H)-3:int(py+H)+4,int(px+H)-3:int(px+H)+4].max() for q in top)) if name=="forward" else None,peaks=[[round(q,1) for q in p] for p in P[:8]]); print(name,out[name],flush=True)
json.dump(out,open(D+"/regions.json","w"),indent=1)

from pk import *
C=np.load(W+'cloudQ2.npy')
for m,mjd in (('180904_045040',58365.2021),('180904_045149',58365.2030),('180909_033722',58370.1515),('180911_033933',58372.1527),('180901_090801',58362.3810),('180901_090950',58362.3823)):
    o=pred(C,[mjd])[0]; ch={}
    for dx in (-.2,-.1,0,.1,.2):
        for dy in (-.2,-.1,0,.1,.2):
            for l in lst2(o[0]+dx,o[1]+dy):
                if l['image'][4:17]==m: ch[l['chip']]=l
    r=[]
    for l in ch.values():
        a,w,_=load(l); x,y=map(float,w.all_world2pix(o[0],o[1],0)); r.append((l['chip'],a.shape[::-1],round(x),round(y)))
    print(m,'%.5f %.5f'%o[:2],r,flush=True)
s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS="14.450009,-16.681193",SIZE='0.01'),timeout=60).text; print('SIA dates',sorted(set(re.findall(r'c4d_(\d{6})',s))))

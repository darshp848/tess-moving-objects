"""Runs measure.py on every image whose files are complete; can be started again."""
import sys,os,subprocess,time
from targets import T; from chips import TARGET,EMPTY
W=sys.argv[1]; t0=time.time()
ex=lambda e,c:os.path.exists(f"{W}/chips/{e}-{c}-dq.fits.gz") and os.path.exists(f"{W}/chips/{e}-{c}-image.fits.gz")
sz=lambda f:os.path.exists(f) and os.path.getsize(f)>20000
while time.time()-t0<1500:
    left=[t[1] for t in T if not os.path.exists(f"{W}/out/{t[1]}.json")]
    if not left: break
    for n in left:
        if ex(*TARGET[n]) and all(ex(*x) for x in EMPTY[n]) and sz(f"{W}/cat/{n}_gaia.csv") and sz(f"{W}/cat/{n}_ps1.csv"):
            r=subprocess.run([sys.executable,"measure.py",W,n],capture_output=True,text=True); print(r.stdout[-300:],r.stderr[-600:],flush=True)
            if r.returncode: T[:]=[t for t in T if t[1]!=n]
    print("left",len(left),flush=True); time.sleep(8)

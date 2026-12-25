"""Finds the exposure number of an image from its time by asking single chips one after the other (header part only)."""
import subprocess,sys,zlib,time
W=sys.argv[1]; a,b,s=map(int,sys.argv[2:5]); ccd=sys.argv[5]
for n in range(a,b,s):
    r=subprocess.run(["curl","-s","-m","20","-A","python-client","-r","0-60000",f"https://www.legacysurvey.org/viewer/image-data/ls-dr11/decam-{n}-{ccd}"],capture_output=True).stdout
    try:
        t=zlib.decompressobj(31).decompress(r); i=t.find(b"DATE-OBS="); print(n,t[i+11:i+30].decode(),flush=True)
    except Exception: pass
    if n%50==0: print("at",n,flush=True)
    time.sleep(.1)

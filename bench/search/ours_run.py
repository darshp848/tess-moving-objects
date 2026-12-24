"""Our search, unchanged code of branch speed, slow range, whole chip, forward and reversed, cube without and with fakes.
usage: ours_run.py SECTOR CAM CCD [tag]   writes times and peak memory to /opt/b/search/<name>/ours_times.json"""
import sys, json, time, os, resource
sys.path.insert(0, '/opt/b/ours')
from search import clean, stack
def cpu(): a = resource.getrusage(resource.RUSAGE_SELF); b = resource.getrusage(resource.RUSAGE_CHILDREN); return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime
if __name__ == '__main__':
    s = list(map(int, sys.argv[1:4])); n = f's{s[0]:04}_{s[1]}_{s[2]}'; d = f'/opt/b/ours/data/{n}'; o = f'/opt/b/search/{n}'; os.makedirs(o, exist_ok=True); f = f'{o}/ours_times.json'
    T = json.load(open(f)) if os.path.exists(f) else {}
    for tag, src in (('', 'cube.npy'), ('_inj', 'cube_inj.npy')):
        if len(sys.argv) > 4 and sys.argv[4] != (tag or 'none'): continue
        for step, fn in (('clean', lambda: clean.run(d, 'slow', src=src, tag=tag)), ('search', lambda: stack.run(d, 'slow', tag=tag))):
            if step + tag in T: continue
            a, c = time.time(), cpu(); fn(); T[step + tag] = dict(wall=time.time() - a, cpu=cpu() - c, peak_child_mb=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024); json.dump(T, open(f, 'w'))
            print(step, tag, T[step + tag], flush=True)

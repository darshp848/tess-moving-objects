"""Cost of our search step alone on the 16 tiles of the region, forward and reversed (cleaned images as input, as for KBMOD)."""
import sys, json, time, resource, tempfile
sys.path.insert(0, '/opt/b/ours')
from search import stack
if __name__ == '__main__':
    n = sys.argv[1]; R = json.load(open(f'/opt/b/data/{n}/region.json')); only = [(x, y) for y in range(R['y0'], R['y0'] + 1024, 256) for x in range(R['x0'], R['x0'] + 1024, 256)]
    c = lambda: sum(q.ru_utime + q.ru_stime for q in (resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)))
    a, b = time.time(), c()
    with tempfile.TemporaryDirectory() as o: stack.run(f'/opt/b/ours/data/{n}', 'slow', only=only, tag='', out=o)
    r = dict(tiles=len(only), directions=2, wall=time.time() - a, cpu=c() - b, peak_mb_one_process=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024, processes=4); json.dump(r, open(f'/opt/b/search/{n}/ours_region_cost.json', 'w')); print(r)

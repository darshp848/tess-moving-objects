"""python monitor.py OUT.csv : one line per second: time, CPU busy share (of all cores), io wait share, network MB/s in, disk MB/s written, used memory GB, dirty+cached GB."""
import sys, time
def snap():
    c = list(map(int, open('/proc/stat').readline().split()[1:9])); n = sum(int(l.split(':')[1].split()[0]) for l in open('/proc/net/dev') if ':' in l and not l.strip().startswith('lo'))
    d = sum(int(l.split()[9]) * 512 for l in open('/proc/diskstats') if l.split()[2] in ('vda', 'sda', 'nvme0n1')); m = {l.split(':')[0]: int(l.split()[1]) / 1e6 for l in open('/proc/meminfo')}
    return time.time(), c, n, d, m
if __name__ == '__main__':
    a = snap()
    with open(sys.argv[1], 'a') as f:
        while 1:
            time.sleep(1); b = snap(); dt = b[0] - a[0]; q = [y - x for x, y in zip(a[1], b[1])]; s = max(sum(q), 1)
            f.write(f'{b[0]:.1f},{1-(q[3]+q[4])/s:.3f},{q[4]/s:.3f},{(b[2]-a[2])/dt/1e6:.1f},{(b[3]-a[3])/dt/1e6:.1f},{b[4]["MemTotal"]-b[4]["MemAvailable"]:.2f},{b[4]["Cached"]:.2f}\n'); f.flush(); a = b

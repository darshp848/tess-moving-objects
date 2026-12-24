"""Read-only file object over HTTPS ranges, so that only the needed parquet columns are fetched."""
import io, time, requests
_S = None
def session():
    global _S
    if _S is None:
        _S = requests.Session()
    return _S
def get(url, a=None, b=None, tries=8):
    h = {} if a is None else {"Range": f"bytes={a}-{b}"}
    for k in range(tries):
        try:
            r = session().get(url, headers=h, timeout=(15, 90))
            if r.status_code in (200, 206):
                if a is None or len(r.content) == b - a + 1:
                    return r.content
        except requests.RequestException:
            pass
        time.sleep(min(30, 1.5 ** k))
    raise IOError(f"failed {url} {a} {b}")
class RangeFile(io.RawIOBase):
    def __init__(self, url, size, tail=1 << 18):
        self.url, self.size, self.pos = url, size, 0
        self.t0 = max(0, size - tail)
        self.tail = get(url, self.t0, size - 1)
        self.nbytes = len(self.tail)
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, o, w=0):
        self.pos = o if w == 0 else self.pos + o if w == 1 else self.size + o
        return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0: return b""
        a = self.pos
        if a >= self.t0: d = self.tail[a - self.t0:a - self.t0 + n]
        else:
            d = get(self.url, a, a + n - 1); self.nbytes += n
        self.pos += n
        return d
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)

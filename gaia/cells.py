"""Sky cells: 0.25 degree for the row order of the index, 1 degree for the scan mask."""
import numpy as np, numba as nb
NR = 720; RCELL = 0.25
_c = np.maximum(np.cos(np.radians(np.arange(NR)*RCELL-90)), np.cos(np.radians(np.arange(1, NR+1)*RCELL-90)))
NXC = np.maximum(1, np.ceil(360*_c/RCELL)).astype(np.int64); OFC = np.r_[0, np.cumsum(NXC)].astype(np.int64); NC = OFC[-1]
@nb.njit(cache=True)
def cellof(ra, dec, NXC, OFC):
    j = min(719, max(0, int((dec+90)/0.25))); return OFC[j]+min(NXC[j]-1, int((ra % 360)*NXC[j]/360))
@nb.njit(cache=True)
def cells(ra, dec, NXC, OFC):
    o = np.empty(len(ra), np.int64)
    for i in range(len(ra)): o[i] = cellof(ra[i], dec[i], NXC, OFC)
    return o
_c1 = np.maximum(np.cos(np.radians(np.arange(180)-90.)), np.cos(np.radians(np.arange(1, 181)-90.))); N1 = np.maximum(1, np.ceil(360*_c1)).astype(np.int64); O1 = np.r_[0, np.cumsum(N1)].astype(np.int64)

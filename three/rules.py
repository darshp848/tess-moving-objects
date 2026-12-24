"""The pass test for one refined orbit. The numbers are fixed in THREE-SECTOR-RULES.md."""
import numpy as np
SEG = (3.5, 4.)


def passes(v, line, cap=True, zlat=3., chi=20., seg=True):
    a, z = np.array(v['a']), np.array(v['z']); zj = v['zj'] if cap else float((a * z).sum() / np.sqrt((a * a).sum()))
    if zj < line or min(z[1:]) < zlat or v['chi'] > chi or v['bound'] >= 1.1 or v['forward'] <= -.05: return False
    return not seg or all(c <= (SEG[0] * max(n - 1, 1) + SEG[1]) * (1 + .09 * q * q / 8) for (c, n), q in zip(v['segchi'], z[1:]))

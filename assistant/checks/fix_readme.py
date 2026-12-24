"""Correct the MAGZERO line of the README that came with the S17 chips."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read(); L = s.split('\n'); k = [i for i, l in enumerate(L) if l.startswith('- `MAGZERO` is per second')]; assert len(k) == 1, k
L[k[0]] = '- **Corrected 13:32 UTC:** `MAGZERO` 25.37 of the 2024-09-08 file does not mean "per second", as this line first said. That image was taken through thick cloud (session A: its stars are 4.9 mag too faint).'
open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('README corrected')

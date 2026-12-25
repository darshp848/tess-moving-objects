"""Data Lab image lists (raw_all, calibrated_all) at the object's place, one line per file. usage: sia.py ra dec"""
import sys, io, urllib.request, warnings; warnings.filterwarnings('ignore'); from astropy.io.votable import parse_single_table
def sia(ra, de, col='calibrated_all'):
    b = urllib.request.urlopen(f'https://datalab.noirlab.edu/sia/{col}?POS={ra},{de}&SIZE=0.005,0.005&VERB=3', timeout=90).read(); return parse_single_table(io.BytesIO(b)).to_table()
if __name__ == '__main__':
    for col in ('calibrated_all', 'raw_all', 'coadd_all'):
        try: t = sia(sys.argv[1], sys.argv[2], col)
        except Exception as e: print(col, repr(e)[:200]); continue
        print(col, len(t), t.colnames if col[0] == 'c' and col[1] == 'a' else '')
        for r in t: print('  ', *[str(r[c])[:90] for c in ('date_obs', 'obs_bandpass', 'exptime', 'prodtype', 'proctype', 'archive_file', 'access_url') if c in t.colnames])

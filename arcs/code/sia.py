"""Data Lab's public image service (NOIRLab): which single images hold a place on a date?"""
import urllib.request, io, warnings; warnings.filterwarnings('ignore'); from astropy.io.votable import parse_single_table
def sia(ra, de, svc='nsa', size=.01):
    b = urllib.request.urlopen(urllib.request.Request(f'https://datalab.noirlab.edu/sia/{svc}?POS={ra:.5f},{de:.5f}&SIZE={size}&VERB=3&MAXREC=5000', headers={'User-Agent': 'python-client'}), timeout=90).read(); return parse_single_table(io.BytesIO(b)).to_table()

import sys,warnings;warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table
t=parse_single_table(sys.argv[1]).to_table(); s=set()
for x in t:
    if '2016B-0288' in str(x['proposal_id']): s.add((str(x['date_obs'])[:19],str(x['prodtype']),str(x['proctype']),str(x['object']),str(x['obs_title']),str(x['target_name']),str(x['exptime']),str(x['obs_bandpass'])[:8],round(float(x['s_ra']),4),round(float(x['s_dec']),4),str(x['obs_creator_name']),str(x['project_code'])))
for r in sorted(s): print(r)

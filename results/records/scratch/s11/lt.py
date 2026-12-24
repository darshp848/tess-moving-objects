from env import *
from search import followup as f
for ra,de in ((214.95292,-28.06763),(214.93,-28.06),(214.97,-28.08)):
    for lay in ('ls-dr10','ls-dr9-south','decaps2','ls-dr10-south'):
        try: L=f.legacy_at(ra,de,lay); print(ra,de,lay,len(L),[x for x in L if '1807' in x[1]])
        except Exception as e: print(ra,de,lay,str(e)[:70])

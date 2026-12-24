"""Worker N: known-object orbit states for sectors after 55.  The frozen pipeline (`0af6b87`) stops at Sector 55 in `known.states`; the lead's later `search/known.py` (`ba507b1a`) covers more and writes the same cache files.
Run with that later version, so that the frozen search finds the file and is not changed.  usage: cd /home/user/revp (a worktree with the later version); python /path/tools/n/states_late.py SECTOR"""
import sys, os; sys.path.insert(0, os.getcwd())
from search import known
known.LAST = int(sys.argv[2]) if len(sys.argv) > 2 else known.LAST
a = known.states(int(sys.argv[1])); print('done', a.shape)

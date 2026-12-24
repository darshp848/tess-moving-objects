# GAIA-READY

**Step 1 (star list and reduction) is final: start it now. Step 2 (linking) follows when the gates have passed; this file will say so.**

## Step 1, sessions A, B and C, from 09:50 UTC
```
git fetch origin && git checkout origin/gaia -- gaia          # my code, on your own branch
pip install pyarrow numba scipy numpy requests healpy
mkdir -p work && python3 gaia/ephem.py work                   # 2 minutes
python3 gaia/starlist.py work/stars > work/stars.log 2>&1     # 20 minutes, 25 GB scratch; then rm -r work/stars/runs work/stars/sruns
nohup python3 gaia/reduce.py work FIRST LAST 1 4 > work/reduce.log 2>&1 &
```
| Session | folders FIRST LAST | window centres later (days from JD 2457900) |
|---|---|---|
| A | 0 965, then all others | -1000 to -280 |
| B | 580 1530 | -250 to 290 |
| C | 1150 1997 | 320 to 950 |

- 4 processes with 2 connections each: 8 connections to the CDN, so stop your other downloads from it. Folders overlap on purpose: links grow up to 160 days outside their window.
- About 12 million rows per second, 7 seconds per folder, 2 hours for a share. It resumes: start the same command again. Output `work/red/revNNNNN.npz`, 2 to 20 MB each, about 6 GB; do not put it into git.
- C: finish the detection counts for distant objects first if they are nearly done. The curve is needed for gate G3.

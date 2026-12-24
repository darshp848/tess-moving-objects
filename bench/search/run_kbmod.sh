cd /opt/b/search; export PYTHONPATH=/opt/b/kbn_site OMP_WAIT_POLICY=passive
r() { echo "== $KBVAR $* $(date -u +%T)"; /opt/b/kb/bin/python -u kbrun.py "$@" 2>&1; echo "exit $?"; }
while pgrep -f "kb/bin/python -u kbrun.py" > /dev/null; do sleep 1; done
KBVAR=fine KBDV=.07 r s0010_1_4 clean_inj fwd corr
r s0010_1_4 clean_inj fwd straight
( cd /opt/b/ours; for n in s0010_1_4 s0013_1_3; do TESS_FAST=1 PYTHONPATH= /opt/b/ours-venv/bin/python /opt/b/search/ours_cost.py $n | tail -1; done )
( unset PYTHONPATH; export KBVAR=check NV=100; KBFAST=1 r s0010_1_4 clean_inj fwd corr time; KBFAST=0 r s0010_1_4 clean_inj fwd corr time )
KBVAR=fine KBDV=.07 r s0010_1_4 clean rev corr
r s0013_1_3 clean_inj fwd straight
r s0013_1_3 clean rev straight
r s0010_1_4 diff_inj fwd corr
r s0010_1_4 diff rev corr
echo QUEUE END
# speed step 0.07 without sigma-G (separate folder name by the variant "nosgfine")
sed "s/if VAR == 'nosg'/if VAR.startswith('nosg')/" kbrun.py > kbrun_v.py; export KBVAR=nosgfine
for a in "clean_inj fwd" "clean rev"; do echo "== $a $(date -u +%T)"; /opt/b/kb/bin/python -u kbrun_v.py s0010_1_4 $a corr 2>&1; echo "exit $?"; done
echo QUEUE END

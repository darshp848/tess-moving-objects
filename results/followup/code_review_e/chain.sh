#!/bin/bash
cd /root/work/rev; P="nice -n 15 /home/user/venv/bin/python"
$P ztf_stack.py 59450 59760 C > stack.log 2>&1
$P ztf_stack.py 59815 60125 D >> stack.log 2>&1
$P ztf_stack.py 60180 60490 E 3 >> stack.log 2>&1
$P ztf_stack.py 60545 60860 F 3 >> stack.log 2>&1
$P ztf_stack.py 59450 60860 CDEF >> stack.log 2>&1
$P j7.py > j7.log 2>&1
$P knownrev.py p1 p2 p3 z2 > known.log 2>&1
$P remeasure.py p1 p2 > remeasure_p12.log 2>&1

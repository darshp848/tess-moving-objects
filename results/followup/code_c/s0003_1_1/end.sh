cd /home/user/work/fu_s3b; N="nice -n 15 ../venv/bin/python"
PK=P $N code/itf.py fitP5.npz > out/itfP.txt 2>&1
PK=Q $N code/short.py fitQ.npz > out/shortQ.txt 2>&1
PK=Q $N code/figs.py > out/figQ.txt 2>&1
PK=P $N code/figs.py > out/figP.txt 2>&1
PK=Q $N code/itf.py fitQ.npz > out/itfQ.txt 2>&1
PK=Q $N code/kn3.py cloudQ2.npy posQ.json > out/kn3Q.txt 2>&1
echo done > out/end.txt

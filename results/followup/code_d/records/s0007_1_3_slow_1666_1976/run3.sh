cd /home/user/fu
Z=/home/user/tess-moving-objects/results/followup/code_d/s7/zs2.py
python3 $Z achlys -32 32 --known "2003 AZ84" --inject 20.0 20.5 21.0
python3 $Z bd70 -32 32 --known "2014 BD70"

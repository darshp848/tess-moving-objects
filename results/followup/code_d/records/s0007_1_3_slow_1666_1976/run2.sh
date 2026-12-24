cd /home/user/fu
Z=/home/user/tess-moving-objects/results/followup/code_d/s7/zs2.py
python3 $Z target -32 32
python3 $Z achlys -32 32 --known 208996 --inject 20.0 20.5 21.0
python3 $Z bd70 -32 32 --known 670857
python3 $Z target -16 16
python3 $Z target -45 45

import sys,os,json,pickle,csv,io,re,time,numpy as np,warnings; warnings.filterwarnings('ignore')
R0='/home/user/tess-moving-objects'; sys.path[:0]=[R0,R0+'/tools/b']
from search import followup as f,orbit,known; from astropy.time import Time; import archives as A
from concurrent.futures import ThreadPoolExecutor
D='/home/user/data/fu/s0011_1_2_slow_1848_1333/'
def cloud(n=1500,lo=-420,hi=420,h=4.,file='orbit.pkl'):
    h_,S=pickle.load(open(D+file,'rb')); return f.Cloud(S,n,lo,hi,h=h),S
